# Rotate the billing-worker TLS certificate

Follow this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. Each certificate is valid for 90 days.

If you have questions, ask in `#billing-oncall`.

## Before you start

- **Do not drain `billing-worker` during the month-end close, which is the first 3 business days of the month.** While it is drained, `billing-worker` does not pick up new invoices.
- Connect to the VPN.
- Confirm that you have the `billing-ops` role. Without the VPN and the role, Vault rejects your request.

## Rotate the certificate

1. Issue the new certificate:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`.

3. Back up the current certificate. You need this copy to roll back.

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

4. Drain `billing-worker`. The drain can take up to 2 minutes.

   ```sh
   billingctl drain --wait 120
   ```

5. Move the new certificate into place:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

6. Restart `billing-worker`:

   ```sh
   sudo systemctl restart billing-worker
   ```

7. Check the health endpoint:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   If the command returns `ok`, continue to step 8. If it returns anything else, [roll back](#roll-back).

8. Resume `billing-worker`:

   ```sh
   billingctl resume
   ```

## Roll back

1. Restore the previous certificate:

   ```sh
   sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
   ```

2. Restart `billing-worker`:

   ```sh
   sudo systemctl restart billing-worker
   ```

3. Repeat the health check from step 7 of the rotation. When it returns `ok`, run `billingctl resume`.
