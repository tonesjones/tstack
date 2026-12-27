# Rotate the billing-worker TLS certificate

Follow this runbook when the `BillingCertExpiring` alert fires. The certificate is valid for 90 days, and the alert fires 14 days before it expires.

## Before you start

- **Do not rotate the certificate during the month-end close, which is the first 3 business days of the month.** `billing-worker` picks up no new invoices while it is drained.
- Connect to the VPN.
- Confirm that you have the `billing-ops` role. Without the VPN and the role, Vault rejects your request.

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

4. Back up the current certificate. You need this copy to roll back.

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

5. Move the new certificate into place:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

6. Restart the service:

   ```sh
   sudo systemctl restart billing-worker
   ```

7. Check the service's health:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   If the command returns `ok`, continue to step 8. If it returns anything else, [roll back](#roll-back).

8. Resume `billing-worker` so that it picks up new invoices again:

   ```sh
   billingctl resume
   ```

## Roll back

If the health check does not return `ok`, restore the previous certificate:

```sh
sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
```

## Get help

Ask in `#billing-oncall`.
