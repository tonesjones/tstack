# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The certificate is valid for 90 days, and the alert fires 14 days before it expires.

The billing worker runs as the `billing-worker` service in systemd.

## Before you start

Vault rejects your request unless you meet both of these conditions:

- You are connected to the VPN.
- You have the `billing-ops` role.

## Rotate the certificate

1. Issue the new certificate.

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`.

3. Drain the billing worker.

   **Warning:** Do not drain the billing worker during the month-end close, which is the first 3 business days of the month. The job runner does not pick up new invoices while the billing worker is drained.

   ```sh
   billingctl drain --wait 120
   ```

   The drain can take up to 2 minutes.

4. Copy `/etc/billing/tls/current.pem` to `/etc/billing/tls/previous.pem`. You need this copy to roll back.

5. Replace the current certificate with the new one.

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

6. Restart the billing worker.

   ```sh
   sudo systemctl restart billing-worker
   ```

7. Check the health endpoint.

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   If the command returns `ok`, continue to step 8. If it returns anything else, [roll back](#roll-back).

8. Resume the billing worker.

   ```sh
   billingctl resume
   ```

## Roll back

Restore `/etc/billing/tls/previous.pem` to `/etc/billing/tls/current.pem`.

## Get help

Ask in `#billing-oncall`.
