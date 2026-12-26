// bimbo_sdk.js - Official JavaScript Wallet & Client SDK for Bimbo Chain ($BMC)
// Dependencies (Node.js / Bundlers): npm install elliptic bn.js crypto-js bs58

const EC = require("elliptic").ec;
const CryptoJS = require("crypto-js");
const bs58 = require("bs58");

const ec = new EC("secp256k1");
const DEFAULT_NODE_URL = "https://bimbochain.com";
const TX_FEE_BMC = 0.00010000;

function hexToWordArray(hex) {
    return CryptoJS.enc.Hex.parse(hex);
}

function sha256Hex(hexData) {
    return CryptoJS.SHA256(hexToWordArray(hexData)).toString(CryptoJS.enc.Hex);
}

function ripemd160Hex(hexData) {
    return CryptoJS.RIPEMD160(hexToWordArray(hexData)).toString(CryptoJS.enc.Hex);
}

function base58CheckEncode(payloadHex) {
    const checksum = sha256Hex(sha256Hex(payloadHex)).slice(0, 8);
    const fullHex = payloadHex + checksum;
    const bytes = Uint8Array.from(Buffer.from(fullHex, "hex"));
    return bs58.encode(bytes);
}

function deriveAddressFromPublicKey(publicKey128Hex) {
    const pubWithPrefix = "04" + publicKey128Hex.trim().toLowerCase();
    const sha = sha256Hex(pubWithPrefix);
    const rip = ripemd160Hex(sha);
    const versioned = "16" + rip;
    const b58 = base58CheckEncode(versioned);
    return "bm2c" + b58.slice(1, 36);
}

class BimboWalletJS {
    /**
     * Generates a new bm2c wallet locally or restores from an existing private key hex.
     * Keep privateKey strictly on the user's local device or secure backend!
     */
    constructor(privateKeyHex = null) {
        if (privateKeyHex) {
            this.keyPair = ec.keyFromPrivate(privateKeyHex.trim().toLowerCase(), "hex");
        } else {
            this.keyPair = ec.genKeyPair();
        }
        this.privateKey = this.keyPair.getPrivate("hex").padStart(64, "0");
        // Uncompressed public key without 0x04 prefix (64 bytes = 128 hex chars, matching Python ecdsa)
        const pubUncompressed = this.keyPair.getPublic(false, "hex");
        this.publicKey = pubUncompressed.slice(2);
        this.address = deriveAddressFromPublicKey(this.publicKey);
    }

    /**
     * Signs a transaction locally for Mainnet broadcast.
     */
    signTransaction(toAddress, amountBmc, timestamp = null) {
        if (!toAddress.startsWith("bm2c")) {
            throw new Error("Recipient address must start with 'bm2c'");
        }
        if (amountBmc <= 0) {
            throw new Error("Amount must be greater than 0");
        }

        const ts = timestamp || Math.floor(Date.now() / 1000);
        const msg = `SEND:${this.address}:${toAddress}:${amountBmc}:${ts}`;
        const msgHash = CryptoJS.SHA256(msg).toString(CryptoJS.enc.Hex);

        const sigObj = this.keyPair.sign(msgHash, { canonical: true });
        const rHex = sigObj.r.toString("hex").padStart(64, "0");
        const sHex = sigObj.s.toString("hex").padStart(64, "0");

        return {
            public_key: this.publicKey,
            signature: rHex + sHex,
            timestamp: ts,
            to: toAddress,
            amount: amountBmc
        };
    }

    /**
     * Cryptographically signs an arbitrary text message (Web3 login / proof of ownership).
     */
    signMessage(message) {
        const prefix = "BIMBOCHAIN_SIGNED_MESSAGE:\n" + message;
        const msgHash = CryptoJS.SHA256(prefix).toString(CryptoJS.enc.Hex);
        const sigObj = this.keyPair.sign(msgHash, { canonical: true });
        const rHex = sigObj.r.toString("hex").padStart(64, "0");
        const sHex = sigObj.s.toString("hex").padStart(64, "0");

        return {
            address: this.address,
            public_key: this.publicKey,
            message: message,
            signature: rHex + sHex
        };
    }
}

class BimboClientJS {
    constructor(nodeUrl = DEFAULT_NODE_URL) {
        this.nodeUrl = nodeUrl.replace(/\/$/, "");
    }

    /**
     * Verifies a cryptographic message signature against a bm2c address (offline, zero RPC needed).
     */
    static verifyMessage(address, message, publicKeyHex, signatureHex) {
        try {
            const derived = deriveAddressFromPublicKey(publicKeyHex);
            if (derived !== address.trim()) return false;

            const prefix = "BIMBOCHAIN_SIGNED_MESSAGE:\n" + message;
            const msgHash = CryptoJS.SHA256(prefix).toString(CryptoJS.enc.Hex);
            const key = ec.keyFromPublic("04" + publicKeyHex.trim().toLowerCase(), "hex");
            const r = signatureHex.slice(0, 64);
            const s = signatureHex.slice(64, 128);
            return key.verify(msgHash, { r, s });
        } catch (e) {
            return false;
        }
    }

    /**
     * Generates a standard payment URI for QR codes and wallet links.
     */
    static generatePaymentUri(toAddress, amountBmc = null, label = null) {
        if (!toAddress || !toAddress.startsWith("bm2c")) {
            throw new Error("Address must start with 'bm2c'");
        }
        let uri = `bimbochain:${toAddress.trim()}`;
        const params = [];
        if (amountBmc !== null && amountBmc > 0) {
            params.push(`amount=${Number(amountBmc).toFixed(8)}`);
        }
        if (label) {
            params.push(`label=${encodeURIComponent(label)}`);
        }
        if (params.length > 0) {
            uri += `?${params.join("&")}`;
        }
        return uri;
    }

    /**
     * Converts any file SHA-256 hex digest into its deterministic bm2c Notary Proof address.
     */
    static sha256ToNotaryAddress(fileSha256Hex) {
        const cleanHash = fileSha256Hex.trim().toLowerCase();
        if (!/^[0-9a-f]{64}$/.test(cleanHash)) {
            throw new Error("Invalid SHA-256 hex string (must be 64 hex characters)");
        }
        const rip = ripemd160Hex(cleanHash);
        const versioned = "16" + rip;
        const b58 = base58CheckEncode(versioned);
        return "bm2c" + b58.slice(1, 36);
    }

    /**
     * Provably Fair HMAC-SHA256 random roll generator for games & raffles.
     */
    static provablyFairRoll(serverSeed, clientSeed, nonce, maxRoll = 100) {
        const payload = `${clientSeed}:${nonce}`;
        const hmacHex = CryptoJS.HmacSHA256(payload, serverSeed).toString(CryptoJS.enc.Hex);
        const sliceInt = parseInt(hmacHex.slice(0, 8), 16);
        const result = (sliceInt % maxRoll) + 1;
        return {
            result,
            maxRoll,
            hmacProof: hmacHex
        };
    }

    async getNetworkStats() {
        const res = await fetch(`${this.nodeUrl}/api/stats`);
        if (!res.ok) throw new Error("Failed to fetch network stats");
        return await res.json();
    }

    async getLatestBlocks() {
        const res = await fetch(`${this.nodeUrl}/api/latest-blocks`);
        if (!res.ok) throw new Error("Failed to fetch latest blocks");
        return await res.json();
    }

    async getWalletState(address) {
        const res = await fetch(`${this.nodeUrl}/api/wallet/state?address=${encodeURIComponent(address.trim())}`);
        if (!res.ok) throw new Error("Failed to fetch wallet state");
        const data = await res.json();
        return {
            address: address.trim(),
            balance: parseFloat(data.balance || 0),
            pending: parseFloat(data.pending || 0),
            session_end: parseInt(data.session_end || 0)
        };
    }

    async checkOrderPayment(orderAddress, expectedBmc) {
        const state = await this.getWalletState(orderAddress);
        return state.balance >= expectedBmc;
    }

    async verifyNotaryProof(fileSha256Hex) {
        const notaryAddress = BimboClientJS.sha256ToNotaryAddress(fileSha256Hex);
        const state = await this.getWalletState(notaryAddress);
        return {
            certified: state.balance > 0,
            notaryAddress,
            proofBalanceBmc: state.balance
        };
    }

    async sendBmc(wallet, toAddress, amountBmc) {
        const payload = wallet.signTransaction(toAddress, amountBmc);
        const res = await fetch(`${this.nodeUrl}/api/wallet/send`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        return { status: res.status, data };
    }
}

module.exports = {
    BimboWalletJS,
    BimboClientJS,
    deriveAddressFromPublicKey,
    TX_FEE_BMC
};
