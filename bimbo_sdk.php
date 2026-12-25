<?php
/**
 * bimbo_sdk.php - Official PHP Client for Bimbo Chain ($BMC)
 * Zero external dependencies (uses native PHP cURL). Ideal for WordPress, WooCommerce & PHP websites.
 */

class BimboClientPHP {
    private $nodeUrl;

    public function __construct($nodeUrl = "https://bimbochain.com") {
        $this->nodeUrl = rtrim($nodeUrl, "/");
    }

    private function getRequest($endpoint) {
        $ch = curl_init($this->nodeUrl . $endpoint);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_TIMEOUT, 10);
        $response = curl_exec($ch);
        $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);

        if ($httpCode !== 200 || !$response) {
            throw new Exception("Failed to connect to Bimbo Chain RPC node.");
        }
        return json_decode($response, true);
    }

    public function getNetworkStats() {
        return $this->getRequest("/api/stats");
    }

    public function getWalletState($address) {
        $cleanAddr = urlencode(trim($address));
        $data = $this->getRequest("/api/wallet/state?address=" . $cleanAddr);
        return [
            "address" => trim($address),
            "balance" => floatval($data["balance"] ?? 0),
            "pending" => floatval($data["pending"] ?? 0),
            "session_end" => intval($data["session_end"] ?? 0)
        ];
    }

    public function checkOrderPayment($orderAddress, $expectedBmc) {
        $state = $this->getWalletState($orderAddress);
        return $state["balance"] >= floatval($expectedBmc);
    }

    public function generatePaymentUri($address, $amountBmc = null) {
        $uri = "bimbochain:" . trim($address);
        if ($amountBmc !== null && $amountBmc > 0) {
            $uri .= "?amount=" . number_format(floatval($amountBmc), 8, '.', '');
        }
        return $uri;
    }
}
?>
