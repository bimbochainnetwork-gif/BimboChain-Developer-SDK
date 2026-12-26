<?php
/**
 * bimbo_sdk.php - Official Zero-Dependency PHP Client SDK for Bimbo Chain ($BMC)
 * Ideal for WordPress, WooCommerce, PrestaShop, and custom PHP e-commerce / gaming backends.
 */

class BimboClientPHP {
    private string $nodeUrl;
    public const TX_FEE_BMC = 0.00010000;

    public function __construct(string $nodeUrl = "https://bimbochain.com") {
        $this->nodeUrl = rtrim($nodeUrl, "/");
    }

    /**
     * Validates that a string matches the native bm2c Base58 address format.
     */
    public static function isValidAddress(string $address): bool {
        return (bool) preg_match('/^bm2c[1-9A-HJ-NP-Za-km-z]{31,35}$/', trim($address));
    }

    /**
     * Generates a standard payment URI for QR codes and wallet links.
     */
    public function generatePaymentUri(string $toAddress, ?float $amountBmc = null, ?string $label = null): string {
        $cleanAddr = trim($toAddress);
        if (!self::isValidAddress($cleanAddr)) {
            throw new InvalidArgumentException("Invalid Bimbo Chain address (must start with bm2c)");
        }

        $uri = "bimbochain:" . $cleanAddr;
        $params = [];
        if ($amountBmc !== null && $amountBmc > 0) {
            $params[] = "amount=" . number_format($amountBmc, 8, ".", "");
        }
        if ($label !== null && $label !== "") {
            $params[] = "label=" . rawurlencode($label);
        }
        if (!empty($params)) {
            $uri .= "?" . implode("&", $params);
        }
        return $uri;
    }

    /**
     * Provably Fair HMAC-SHA256 random roll generator for PHP games and raffles.
     */
    public static function provablyFairRoll(string $serverSeed, string $clientSeed, int $nonce, int $maxRoll = 100): array {
        $payload = $clientSeed . ":" . $nonce;
        $hmacHex = hash_hmac("sha256", $payload, $serverSeed);
        $sliceInt = hexdec(substr($hmacHex, 0, 8));
        $result = ($sliceInt % $maxRoll) + 1;

        return [
            "result" => $result,
            "max_roll" => $maxRoll,
            "hmac_proof" => $hmacHex
        ];
    }

    /**
     * Computes local SHA-256 fingerprint of any file on disk and checks its Mainnet Notary proof.
     */
    public function verifyNotaryFile(string $filePath): array {
        if (!file_exists($filePath) || !is_readable($filePath)) {
            throw new RuntimeException("File not found or unreadable: " . $filePath);
        }
        $sha256Hex = hash_file("sha256", $filePath);
        $notaryAddr = self::sha256ToNotaryAddress($sha256Hex);
        $state = $this->getWalletState($notaryAddr);

        return [
            "file" => basename($filePath),
            "sha256" => $sha256Hex,
            "notary_address" => $notaryAddr,
            "certified" => ($state["balance"] > 0),
            "proof_balance_bmc" => $state["balance"]
        ];
    }

    /**
     * Converts a 64-char SHA-256 hex string into its deterministic bm2c Notary Proof address.
     */
    public static function sha256ToNotaryAddress(string $sha256Hex): string {
        $cleanHash = strtolower(trim($sha256Hex));
        if (!preg_match('/^[0-9a-f]{64}$/', $cleanHash)) {
            throw new InvalidArgumentException("Invalid SHA-256 hex string");
        }
        $rawBytes = hex2bin($cleanHash);
        $ripemd160 = hash("ripemd160", $rawBytes, true);
        $versioned = "\x16" . $ripemd160;
        $checksum = substr(hash("sha256", hash("sha256", $versioned, true), true), 0, 4);
        $b58 = self::base58Encode($versioned . $checksum);
        return "bm2c" . substr($b58, 1, 35);
    }

    private static function base58Encode(string $bytes): string {
        $alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
        $digits =;
        $len = strlen($bytes);
        for ($i = 0; $i < $len; $i++) {
            $carry = ord($bytes[$i]);
            for ($j = 0; $j < count($digits); $j++) {
                $carry += $digits[$j] << 8;
                $digits[$j] = $carry % 58;
                $carry = intdiv($carry, 58);
            }
            while ($carry > 0) {
                $digits[] = $carry % 58;
                $carry = intdiv($carry, 58);
            }
        }
        $res = "";
        for ($i = 0; $i < $len - 1 && ord($bytes[$i]) === 0; $i++) {
            $res .= "1";
        }
        for ($i = count($digits) - 1; $i >= 0; $i--) {
            $res .= $alphabet[$digits[$i]];
        }
        return $res;
    }

    private function httpGetJson(string $endpoint): array {
        $url = $this->nodeUrl . $endpoint;
        $ctx = stream_context_create([
            "http" => [
                "method" => "GET",
                "timeout" => 10,
                "header" => "Accept: application/json\r\n"
            ]
        ]);
        $raw = @file_get_contents($url, false, $ctx);
        if ($raw === false) {
            throw new RuntimeException("Failed to reach Bimbo Chain node at " . $url);
        }
        $decoded = json_decode($raw, true);
        return is_array($decoded) ? $decoded : [];
    }

    public function getNetworkStats(): array {
        return $this->httpGetJson("/api/stats");
    }

    public function getLatestBlocks(): array {
        return $this->httpGetJson("/api/latest-blocks");
    }

    public function getNetworkPeers(): array {
        return $this->httpGetJson("/api/peers");
    }

    public function getWalletState(string $address): array {
        $cleanAddr = trim($address);
        if (!self::isValidAddress($cleanAddr)) {
            throw new InvalidArgumentException("Invalid Bimbo Chain address");
        }
        $data = $this->httpGetJson("/api/wallet/state?address=" . urlencode($cleanAddr));
        return [
            "address" => $cleanAddr,
            "balance" => (float) ($data["balance"] ?? 0),
            "pending" => (float) ($data["pending"] ?? 0),
            "session_end" => (int) ($data["session_end"] ?? 0)
        ];
    }

    public function checkOrderPayment(string $orderAddress, float $expectedBmc): bool {
        $state = $this->getWalletState($orderAddress);
        return $state["balance"] >= $expectedBmc;
    }
}
