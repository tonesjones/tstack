# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. A certificate is valid for 90 days.

The billing worker is the `billing-worker` service in systemd.

## Before you start

- **Do not rotate the certificate during the month-end close (the first 3 business days of the month).** The drain in step 2 stops the job runner from picking up new invoices.
- Connect to the VPN.
- Make sure that you have the `billing-ops` role. Without it, Vault rejects you.

## Rotate the certificate

1. Issue the new certificate, and save the output to `/etc/billing/tls/new.pem`:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Drain the worker. The drain can take up to 2 minutes.

   ```sh
   billingctl drain --wait 120
   ```

3. Copy `/etc/billing/tls/current.pem` to `/etc/billing/tls/previous.pem`. You need this copy to roll back.

4. Replace the current certificate with the new one:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the service:

   ```sh
   sudo systemctl restart billing-worker
   ```

6. Check the health of the service:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   If the output is not `ok`, [roll back](#roll-back).

7. Undrain the worker:

   ```sh
   billingctl resume
   ```

## Roll back

Restore `/etc/billing/tls/previous.pem` as `/etc/billing/tls/current.pem`.

This runbook does not say what to do after you restore the file, such as whether to restart or undrain the worker. Ask in `#billing-oncall`.

## Get help

Ask in `#billing-oncall`.
