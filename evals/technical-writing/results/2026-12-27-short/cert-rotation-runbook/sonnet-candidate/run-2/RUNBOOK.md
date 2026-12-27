# Rotate the TLS certificate for `billing-worker`

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. Each certificate is valid for 90 days.

## Before you start

> **Warning:** Do not rotate the certificate during month-end close (the first 3 business days of the month). While `billing-worker` is drained, the job runner does not pick up new invoices.

Make sure that you have both of the following:

- A VPN connection
- The `billing-ops` role, without which Vault rejects you

## Rotate the certificate

1. Issue the new certificate:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`.
3. Drain `billing-worker`. The drain can take up to 2 minutes.

   ```sh
   billingctl drain --wait 120
   ```

4. Back up the current certificate. You need this file if you have to roll back.

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

5. Replace the current certificate with the new one:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

6. Restart the service:

   ```sh
   sudo systemctl restart billing-worker
   ```

7. Check the health endpoint:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The expected response is `ok`. If you get anything else, go to [Roll back](#roll-back).

8. Undrain `billing-worker`:

   ```sh
   billingctl resume
   ```

## Roll back

Restore `/etc/billing/tls/previous.pem` to `/etc/billing/tls/current.pem`.

This runbook does not yet say whether to restart or undrain `billing-worker` after the restore. Ask in `#billing-oncall` before you do either.

## Get help

Ask in `#billing-oncall`.
