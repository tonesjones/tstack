# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. The certificate is valid for 90 days.

The billing worker runs as the systemd service `billing-worker`. This runbook uses that name throughout.

## Check before you start

Confirm all three conditions before you run any command.

- You are connected to the VPN.
- You have the `billing-ops` role. Vault rejects requests without it.
- Today is not in month-end close, which is the first 3 business days of the month. Draining the worker stops the job runner from picking up new invoices. If today is in that window, wait until it ends.

## Issue a new certificate

1. Run the Vault command:

   ```
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

2. Save the output to `/etc/billing/tls/new.pem`. The swap step uses this file.

## Back up the current certificate

3. Copy the current certificate to `previous.pem`. Do this before the swap. The swap replaces `current.pem`.

   ```
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

## Drain the worker

4. Drain the worker and wait for it to finish:

   ```
   billingctl drain --wait 120
   ```

   The command can take up to 2 minutes.

## Swap the certificate

5. Move the new certificate into place:

   ```
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

## Restart and check the service

6. Restart the service:

   ```
   sudo systemctl restart billing-worker
   ```

7. Check the health endpoint:

   ```
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The output must be `ok`. If it is not `ok`, go to [Roll back](#roll-back).

## Resume the worker

8. Resume the worker so it picks up invoices again:

   ```
   billingctl resume
   ```

## Roll back

Use this section only when the health check does not return `ok`.

1. Restore the previous certificate as the current one:

   ```
   sudo cp /etc/billing/tls/previous.pem /etc/billing/tls/current.pem
   ```

2. Open item: this runbook does not say whether you restart `billing-worker` or run `billingctl resume` after a rollback. Ask in #billing-oncall before you do either.

## Get help

Post questions in #billing-oncall.
