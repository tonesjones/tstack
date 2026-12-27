# Billing worker certificate rotation

Use this runbook to rotate the TLS certificate for the billing worker. The `billing-worker` systemd service runs the worker.

The certificate is valid for 90 days. The alert `BillingCertExpiring` fires 14 days before expiry. Rotate the certificate when that alert fires.

## Before you start

- Connect to the VPN.
- Confirm that you have the `billing-ops` role. Vault rejects the request without it.
- Confirm that today is not in month-end close, which is the first 3 business days of the month. Draining stops the job runner from picking up new invoices. Do not drain during month-end close.

## Rotate the certificate

1. Issue a new certificate:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

   Save the output to `/etc/billing/tls/new.pem`. You need this file in step 4.

2. Drain the worker. This can take up to 2 minutes.

   ```sh
   billingctl drain --wait 120
   ```

3. Back up the current certificate. You need this file to roll back.

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

4. Replace the current certificate with the new one.

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the service.

   ```sh
   sudo systemctl restart billing-worker
   ```

6. Check the health endpoint. The response must be `ok`.

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

7. If the response is not `ok`, roll back to the previous certificate. Then restart the service and check the health endpoint again.

   ```sh
   sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
   sudo systemctl restart billing-worker
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The source does not say what to do when the rollback check also fails. Ask in #billing-oncall before you resume the worker.

8. When the health check returns `ok`, resume the worker.

   ```sh
   billingctl resume
   ```

## Get help

Ask in #billing-oncall.
