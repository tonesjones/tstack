# Rotate the billing-worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. A certificate is valid for 90 days.

## Before you start

> **Warning:** Do not run this procedure during the month-end close (the first 3 business days of the month). While `billing-worker` is drained, the job runner does not pick up new invoices.

Make sure that:

- You are connected to the VPN.
- You have the `billing-ops` role. Without it, Vault rejects you.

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

4. Back up the current certificate. You need this copy if you have to roll back.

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

   The expected response is `ok`. If you get any other result, [roll back](#roll-back).

8. Resume `billing-worker`:

   ```sh
   billingctl resume
   ```

## Roll back

Restore the previous certificate:

```sh
sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
```

This runbook does not yet say what to do after the restore, such as whether to restart the service or resume `billing-worker`. Ask in `#billing-oncall`.

## Get help

Ask in `#billing-oncall`.
