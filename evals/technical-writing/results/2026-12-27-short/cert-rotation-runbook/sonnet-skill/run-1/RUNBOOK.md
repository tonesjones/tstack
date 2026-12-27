# Rotate the TLS certificate for `billing-worker`

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. Certificates are valid for 90 days. `billing-worker` is both the worker's name and its systemd service name.

> **Warning:** Do not run this procedure during month-end close (the first 3 business days of the month). While `billing-worker` is drained, the job runner does not pick up new invoices.

## Check the prerequisites

1. Connect to the VPN.
2. Confirm that you have the `billing-ops` role. Without it, Vault rejects your request.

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

4. Back up the current certificate. You need the backup if you have to roll back.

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

   If the response is not `ok`, [roll back](#roll-back). Otherwise, continue to step 8.

8. Resume `billing-worker`:

   ```sh
   billingctl resume
   ```

## Roll back

Restore the certificate from `/etc/billing/tls/previous.pem`.

## Get help

Ask in `#billing-oncall`.
