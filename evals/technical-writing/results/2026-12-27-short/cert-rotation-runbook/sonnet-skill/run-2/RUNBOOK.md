# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. A certificate is valid for 90 days.

## Check before you start

- **Do not rotate the certificate during month-end close (the first 3 business days of the month).** While the worker is drained, the job runner does not pick up new invoices.
- Connect to the VPN.
- Make sure that you have the `billing-ops` role. Without it, Vault rejects you.

## Rotate the certificate

1. Issue the new certificate and save the output to `/etc/billing/tls/new.pem`:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Drain the worker. The drain can take up to 2 minutes.

   ```sh
   billingctl drain --wait 120
   ```

3. Back up the current certificate:

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

4. Replace the current certificate with the new one:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the `billing-worker` service:

   ```sh
   sudo systemctl restart billing-worker
   ```

6. Check the health endpoint:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The expected response is `ok`. If you get any other result, [roll back](#roll-back) before you continue.

7. Resume the worker:

   ```sh
   billingctl resume
   ```

## Roll back

Restore the previous certificate:

```sh
sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
```

## Get help

Ask in `#billing-oncall`.
