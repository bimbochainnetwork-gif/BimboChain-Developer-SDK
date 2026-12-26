// bimbo_sdk.js - Official JavaScript Wallet & Client SDK for Bimbo Chain ($BMC)
// Dependencies (Node.js / Bundlers): npm install elliptic bn.js crypto-js bs58

const EC = require("elliptic").ec;
const CryptoJS = require("crypto-js");
const bs58 = require("bs58");

const ec = new EC("secp256k1");
const DEFAULT_NODE_URL = "https://bimbochain.com";
const TX_FEE_BMC = 0.00010000;
const BASE58_REGEX = /^bm2c[1-9A-HJ-NP-Za-km-z]{31,35}$/;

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

function isValidAddress(address) {
    if (typeof address !== "string") return false;
    return BASE58_REGEX.test(address.trim());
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
        const pubUncompressed = this.keyPair.getPublic(false, "hex");
        this.publicKey = pubUncompressed.slice(2);
        this.address = deriveAddressFromPublicKey(this.publicKey);
    }

    /**
     * Signs a transaction locally for Mainnet broadcast.
     */
    signTransaction(toAddress, amountBmc, timestamp = null) {
        if (!isValidAddress(toAddress)) {
            throw new Error("Invalid recipient address format (must be valid bm2c address)");
        }
        if (amountBmc <= 0) {
            throw new Error("Amount must be greater than 0");
        }

        const ts = timestamp || Math.floor(Date.now() / 1000);
        const cleanTo = toAddress.trim();
        const msg = `SEND:${this.address}:${cleanTo}:${amountBmc}:${ts}`;
        const msgHash = CryptoJS.SHA256(msg).toString(CryptoJS.enc.Hex);

        const sigObj = this.keyPair.sign(msgHash, { canonical: true });
        const rHex = sigObj.r.toString("hex").padStart(64, "0");
        const sHex = sigObj.s.toString("hex").padStart(64, "0");

        return {
            public_key: this.publicKey,
            signature: rHex + sHex,
            timestamp: ts,
            to: cleanTo,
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

    static isValidAddress(address) {
        return isValidAddress(address);
    }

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

    static generatePaymentUri(toAddress, amountBmc = null, label = null) {
        if (!isValidAddress(toAddress)) {
            throw new Error("Invalid bm2c address");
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

    async getBlockRange(fromHeight, toHeight) {
        const res = await fetch(`${this.nodeUrl}/api/blocks?from=${Number(fromHeight)}&to=${Number(toHeight)}`);
        if (!res.ok) throw new Error("Failed to fetch block range");
        return await res.json();
    }

    async getNetworkPeers() {
        const res = await fetch(`${this.nodeUrl}/api/peers`);
        if (!res.ok) throw new Error("Failed to fetch active peers");
        return await res.json();
    }

    async getWalletState(address) {
        if (!isValidAddress(address)) {
            throw new Error("Invalid bm2c address");
        }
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

    async waitForConfirmation(orderAddress, expectedBmc, timeoutSeconds = 300, pollIntervalSeconds = 10) {
        const deadline = Date.now() + timeoutSeconds * 1000;
        while (Date.now() < deadline) {
            const paid = await this.checkOrderPayment(orderAddress, expectedBmc);
            if (paid) return true;
            await new Promise((resolve) => setTimeout(resolve, pollIntervalSeconds * 1000));
        }
        return false;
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

    async batchSendBmc(wallet, recipients, delayMs = 1500) {
        const results = [];
        for (const item of recipients) {
            const res = await this.sendBmc(wallet, item.to, item.amount);
            results.push({ to: item.to, amount: item.amount, response: res });
            if (delayMs > 0) {
                await new Promise((resolve) => setTimeout(resolve, delayMs));
            }
        }
        return results;
    }
}

module.exports = {
    BimboWalletJS,
    BimboClientJS,
    deriveAddressFromPublicKey,
    isValidAddress,
    TX_FEE_BMC
};
