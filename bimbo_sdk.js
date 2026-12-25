// bimbo_sdk.js - Official JavaScript Client for Bimbo Chain ($BMC)
const DEFAULT_NODE_URL = "https://bimbochain.com";

class BimboClientJS {
    constructor(nodeUrl = DEFAULT_NODE_URL) {
        this.nodeUrl = nodeUrl.replace(/\/$/, "");
    }

    async getNetworkStats() {
        const res = await fetch(`${this.nodeUrl}/api/stats`);
        if (!res.ok) throw new Error("Failed to fetch network stats");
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

    async getCirculatingSupplyAndRichList() {
        const res = await fetch(`${this.nodeUrl}/api/failover-state`);
        if (!res.ok) throw new Error("Failed to fetch network state");
        const data = await res.json();
        const balances = data.balances || {};
        const DECIMALS = 1e18;
        const TOTAL_SUPPLY = 21000000;
        const MINING_POOL = "bm2c13keFG6xSyAVDCN2msttqaJa81Cbvv4UV";

        const poolRemaining = (Number(balances[MINING_POOL] || 0)) / DECIMALS;
        const circulatingSupply = TOTAL_SUPPLY - poolRemaining;

        const richList = Object.entries(balances)
            .map(([address, units]) => ({
                address,
                balance: Number(units) / DECIMALS
            }))
            .sort((a, b) => b.balance - a.balance)
            .slice(0, 100);

        return { circulatingSupply, richList };
    }
}

if (typeof module !== "undefined") {
    module.exports = { BimboClientJS };
}
