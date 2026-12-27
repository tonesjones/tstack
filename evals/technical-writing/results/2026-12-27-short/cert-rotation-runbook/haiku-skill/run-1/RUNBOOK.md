# Rotate the billing worker TLS certificate

The billing worker's certificate is valid for 90 days. The alert `BillingCertExpiring` fires 14 days before it expires. Rotate the certificate when that alert fires.

## Before you start

Confirm all three. If one fails, stop and fix it first.

- You are on the VPN. Vault rejects requests from outside it.
- Your account has the `billing-ops` role. Vault rejects requests without it.
- It is not month-end close. Do not rotate during the first 3 business days of the month. The drain stops the job runner from picking up new invoices.

## Rotate the certificate

1. Issue the new certificate. Save the output to `/etc/billing/tls/new.pem`.

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Drain the billing worker. The drain can take up to 2 minutes.

   ```
   billingctl drain --wait 120
   ```

3. Back up the current certificate. The rollback step needs this copy.

   ```
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

4. Swap in the new certificate.

   ```
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the worker. Its systemd unit is `billing-worker`.

   ```
   sudo systemctl restart billing-worker
   ```

6. Check the health endpoint. The response must be `ok`. If it is not, go to [If the health check fails](#if-the-health-check-fails).

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

7. Resume the worker. Run this only after the health check returns `ok`.

   ```
   billingctl resume
   ```

## If the health check fails

Restore the previous certificate, restart the worker, and check the health endpoint again.

```
sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
sudo systemctl restart billing-worker
curl -s https://billing.internal.example.com:8443/healthz
```

Do not run `billingctl resume` until the health check returns `ok`. If it still does not return `ok`, or you are unsure what to do next, ask in #billing-oncall.

## Get help

Ask in #billing-oncall.
