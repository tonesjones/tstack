# Rotate the billing worker TLS certificate

The certificate is valid for 90 days. The `BillingCertExpiring` alert fires 14 days before it expires. The worker runs as the systemd service `billing-worker`.

## Before you start

1. Connect to the VPN.
2. Confirm that you have the `billing-ops` role. Vault rejects requests without it.

## Rotate the certificate

1. Issue a new certificate:

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`. Step 6 uses this file.
3. Do not drain the worker during month-end close. Month-end close is the first 3 business days of the month. A drain stops the job runner from picking up new invoices.
4. Drain the worker. The drain can take up to 2 minutes:

   ```
   billingctl drain --wait 120
   ```

5. Back up the current certificate. Do this before the swap, so you can roll back:

   ```
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

6. Swap in the new certificate:

   ```
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

7. Restart the service:

   ```
   sudo systemctl restart billing-worker
   ```

8. Check the health endpoint:

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The expected output is `ok`. If the output is anything else, go to [If the health check fails](#if-the-health-check-fails). Do not resume yet.

9. Resume the worker:

   ```
   billingctl resume
   ```

## If the health check fails

1. Restore the previous certificate:

   ```
   sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
   ```

2. Restart the service again:

   ```
   sudo systemctl restart billing-worker
   ```

3. Check the health endpoint again:

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

4. If the output is `ok`, resume the worker:

   ```
   billingctl resume
   ```

5. If the output is not `ok`, leave the worker drained. Ask in #billing-oncall before you resume.

## Get help

Ask questions in #billing-oncall.
