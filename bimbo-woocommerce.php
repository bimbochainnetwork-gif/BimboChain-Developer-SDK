<?php
/**
 * Plugin Name: Bimbo Chain ($BMC) Payment Gateway for WooCommerce
 * Description: Accept native Bimbo Coin ($BMC) payments directly on your WooCommerce store with zero third-party fees.
 * Version: 1.0.0
 * Author: Bimbo Chain Network
 */

if (!defined('ABSPATH')) exit;

add_action('plugins_loaded', 'bimbo_init_wc_gateway');

function bimbo_init_wc_gateway() {
    if (!class_exists('WC_Payment_Gateway')) return;

    class WC_Gateway_BimboChain extends WC_Payment_Gateway {
        public function __construct() {
            $this->id = 'bimbochain_bmc';
            $this->method_title = 'Bimbo Chain ($BMC)';
            $this->method_description = 'Accept native $BMC payments on Bimbo Chain Mainnet.';
            $this->has_fields = false;

            $this->init_form_fields();
            $this->init_settings();

            $this->title = $this->get_option('title');
            $this->description = $this->get_option('description');
            $this->bmc_address = $this->get_option('bmc_address');
            $this->bmc_rate = floatval($this->get_option('bmc_rate', 1.0));
            $this->node_url = rtrim($this->get_option('node_url', 'https://bimbochain.com'), '/');

            add_action('woocommerce_update_options_payment_gateways_' . $this->id, array($this, 'process_admin_options'));
            add_action('woocommerce_thankyou_' . $this->id, array($this, 'thankyou_page'));
        }

        public function init_form_fields() {
            $this->form_fields = array(
                'enabled' => array(
                    'title' => 'Enable/Disable',
                    'type' => 'checkbox',
                    'label' => 'Enable Bimbo Coin ($BMC) Payment',
                    'default' => 'yes'
                ),
                'title' => array(
                    'title' => 'Title',
                    'type' => 'text',
                    'default' => 'Pay with Bimbo Coin ($BMC)'
                ),
                'description' => array(
                    'title' => 'Customer Message',
                    'type' => 'textarea',
                    'default' => 'Send exact $BMC amount to our Mainnet address. Fast confirmation (~60s block time).'
                ),
                'bmc_address' => array(
                    'title' => 'Your Merchant bm2c Address',
                    'type' => 'text',
                    'description' => 'Enter your Bimbo Chain wallet address starting with bm2c.'
                ),
                'bmc_rate' => array(
                    'title' => 'Price of 1 BMC in Store Currency',
                    'type' => 'text',
                    'default' => '1.00',
                    'description' => 'Example: if 1 BMC = $10, enter 10.'
                ),
                'node_url' => array(
                    'title' => 'Bimbo Chain RPC Node URL',
                    'type' => 'text',
                    'default' => 'https://bimbochain.com'
                )
            );
        }

        public function process_payment($order_id) {
            $order = wc_get_order($order_id);
            $bmc_amount = round($order->get_total() / max($this->bmc_rate, 0.00000001), 8);
            $order->update_meta_data('_bimbo_expected_bmc', $bmc_amount);
            $order->update_status('on-hold', sprintf('Awaiting %s BMC payment to %s', $bmc_amount, $this->bmc_address));
            $order->save();

            WC()->cart->empty_cart();
            return array(
                'result' => 'success',
                'redirect' => $this->get_return_url($order)
            );
        }

        public function thankyou_page($order_id) {
            $order = wc_get_order($order_id);
            $bmc_amount = $order->get_meta('_bimbo_expected_bmc');
            echo '<div style="padding:15px; border:1px solid #ccc; border-radius:8px; margin:15px 0;">';
            echo '<h3>Complete Your Bimbo Coin ($BMC) Payment</h3>';
            echo '<p><strong>Amount to Send:</strong> <code>' . esc_html($bmc_amount) . ' BMC</code></p>';
            echo '<p><strong>Send To Address:</strong> <code>' . esc_html($this->bmc_address) . '</code></p>';
            echo '<p><small>Network Fee: 0.00010000 BMC | Explorer: <a href="https://bimboscan.com" target="_blank">BimboScan</a></small></p>';
            echo '</div>';
        }
    }

    add_filter('woocommerce_payment_gateways', function($methods) {
        $methods[] = 'WC_Gateway_BimboChain';
        return $methods;
    });
}

