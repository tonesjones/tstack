# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. Each certificate is valid for 90 days.

The billing worker runs as the `billing-worker` service in systemd.

## Before you start

**Warning:** Do not rotate the certificate during the month-end close, which is the first 3 business days of the month. The rotation drains the worker, and a drained worker does not pick up new invoices.

- Connect to the VPN.
- Confirm that you have the `billing-ops` role. Without the VPN and the role, Vault rejects your request.

## Rotate the certificate

1. Issue the new certificate:

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`.

3. Drain the worker. The drain can take up to 2 minutes.

   ```
   billingctl drain --wait 120
   ```

4. Back up the current certificate. You need this copy to roll back.

   ```
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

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

   If the command returns `ok`, continue to step 8. If it returns anything else, [roll back](#roll-back).

8. Resume the worker:

   ```
   billingctl resume
   ```

## Roll back

Restore the previous certificate:

```
sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
```

The steps after the restore are not documented. Ask in `#billing-oncall` whether to restart `billing-worker` and when to resume it.

## Get help

Ask questions in `#billing-oncall`.
