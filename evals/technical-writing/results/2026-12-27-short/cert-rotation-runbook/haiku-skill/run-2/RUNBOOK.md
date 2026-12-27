# Rotate the billing worker TLS certificate

The billing worker's TLS certificate is valid for 90 days. The alert `BillingCertExpiring` fires 14 days before it expires, so rotate the certificate when that alert fires. Vault issues the new certificate.

## Before you start

- Connect to the VPN.
- Confirm that you have the `billing-ops` role. Vault rejects the request without it.
- Do not drain the worker during month-end close, which is the first 3 business days of the month. A drained job runner stops picking up new invoices.

## Rotate the certificate

1. Issue the new certificate. Save the output to `/etc/billing/tls/new.pem`. You use this file in step 4.

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Back up the current certificate. This file is what you roll back to.

   ```
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

3. Drain the billing worker. The drain can take up to 2 minutes.

   ```
   billingctl drain --wait 120
   ```

4. Swap in the new certificate.

   ```
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the service. The systemd unit is `billing-worker`.

   ```
   sudo systemctl restart billing-worker
   ```

6. Check the health endpoint. The output must be `ok`. If it is anything else, go to [Roll back](#roll-back).

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

7. Resume the billing worker.

   ```
   billingctl resume
   ```

## Roll back

Roll back only if the health check in step 6 does not return `ok`.

1. Restore the previous certificate.

   ```
   sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
   ```

2. Restart the service.

   ```
   sudo systemctl restart billing-worker
   ```

3. Check the health endpoint again. The output must be `ok`.

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

## Questions

Ping #billing-oncall.
