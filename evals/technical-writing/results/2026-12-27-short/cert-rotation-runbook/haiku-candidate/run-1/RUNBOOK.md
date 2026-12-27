# Rotate the billing worker TLS certificate

Use this runbook when the `BillingCertExpiring` alert fires. The alert fires 14 days before the certificate expires. The certificate is valid for 90 days.

The billing worker runs as the systemd unit `billing-worker`.

## Prerequisites

- Connect to the VPN.
- Confirm that your account has the `billing-ops` role. Vault rejects requests without it.

## Rotate the certificate

1. Issue the new certificate. Run:

   ```sh
   vault write pki/issue/billing common_name=billing.internal.example.com ttl=2160h
   ```

   Save the output to `/etc/billing/tls/new.pem`. Step 4 uses this file.

2. Drain the billing worker.

   > **Warning:** Do not drain during month-end close, which is the first 3 business days of the month. While the worker is drained, the job runner picks up no new invoices.

   Run:

   ```sh
   billingctl drain --wait 120
   ```

   The command can take up to 2 minutes.

3. Back up the current certificate. Run:

   ```sh
   sudo cp /etc/billing/tls/current.pem /etc/billing/tls/previous.pem
   ```

   The backup lets you roll back in step 6. Complete this step before step 4.

4. Swap in the new certificate. Run:

   ```sh
   sudo mv /etc/billing/tls/new.pem /etc/billing/tls/current.pem
   ```

5. Restart the service. Run:

   ```sh
   sudo systemctl restart billing-worker
   ```

6. Check the health endpoint. Run:

   ```sh
   curl -s https://billing.internal.example.com:8443/healthz
   ```

   The output must be `ok`. If the output is anything else, follow [Roll back](#roll-back).

7. Resume the billing worker. Run this step only after step 6 returns `ok`. Run:

   ```sh
   billingctl resume
   ```

## Roll back

Use this section only when the health check in step 6 does not return `ok`.

1. Put `/etc/billing/tls/previous.pem` back in place as `/etc/billing/tls/current.pem`. The source runbook does not give the exact command. Confirm the command with #billing-oncall before you run it.
2. Restart the service with `sudo systemctl restart billing-worker`, then check the health endpoint again. The source runbook does not say to do this step. Confirm it with #billing-oncall.
3. Do not run `billingctl resume` until #billing-oncall tells you to. The worker stays drained until then.

## Open questions

The source runbook does not answer these. Confirm each one with #billing-oncall, and update this runbook after you do:

- The exact command to restore `previous.pem` during a rollback.
- Whether to restart the service and check `healthz` after a rollback.
- Whether to run `billingctl resume` after a rollback.
- The format of the `vault write` output. The runbook does not say whether `new.pem` holds only the certificate.

## Escalation

If a step fails or the health check stays down, ask in #billing-oncall. Give the alert name, the step number, and the command output.
