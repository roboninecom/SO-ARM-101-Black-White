# Assembly steps

Treat `steps.json` as the source for both arms. After every change to it, run
`python illustrations/sync_steps.py` and include the refreshed `steps.xlsx`
with the change. Never edit the generated step rows by hand.

Count `preparation` once per prepared servo and `hardware` once per assembly
step. Check both against the combined inventory before publishing.
