# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. Each certificate is valid for 90 days.

The billing worker runs as the `billing-worker` service in systemd.

## Before you start

**Warning:** Do not drain the consumer during the month-end close, which is the first 3 business days of the month. While the consumer is drained, the job runner does not pick up new invoices.

1. Connect to the VPN.
2. Confirm that you have the `billing-ops` role. Without the VPN and the role, Vault rejects your request.

## Rotate the certificate

1. Issue the new certificate:

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`.

3. Drain the consumer. The drain can take up to 2 minutes.

   ```
   billingctl drain --wait 120
   ```

4. Copy `/etc/billing/tls/current.pem` to `/etc/billing/tls/previous.pem`. You need this copy if you roll back.

5. Replace the current certificate with the new one:

   ```
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

6. Restart the service:

   ```
   sudo systemctl restart billing-worker
   ```

7. Check the health endpoint:

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   If the command does not return `ok`, go to [Roll back](#roll-back). If it returns `ok`, continue.

8. Resume the consumer:

   ```
   billingctl resume
   ```

## Roll back

Restore `/etc/billing/tls/previous.pem` to `/etc/billing/tls/current.pem`.

## Get help

Ask in `#billing-oncall`.
