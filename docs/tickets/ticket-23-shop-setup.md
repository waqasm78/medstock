# Ticket 23: Shop PC, Wi-Fi, Auto-start, Backup and Remote Access
PRD: 10.13. Branch: `ticket-23-deploy`

## Show the AI
`config/settings.py`, `requirements.txt`, `scripts/backup.py`

## Steps
1. Add `waitress` and `whitenoise` to `requirements.txt`. Add the WhiteNoise middleware directly after `SecurityMiddleware`, and `STATIC_ROOT = PROJECT_ROOT / "staticfiles"`.
2. `.env.local`: `DEBUG=False`; add the PC's address and name to `ALLOWED_HOSTS`.
3. `scripts\start_medstock.bat`:
   ```
   cd /d %~dp0..\src
   ..\.venv\Scripts\python.exe manage.py collectstatic --noinput
   ..\.venv\Scripts\waitress-serve.exe --listen=0.0.0.0:8000 --threads=8 config.wsgi:application
   ```
4. Reserve a fixed IP for the PC in the router.
5. In an Administrator terminal (change path and user; `/rp *` asks for the password):
   ```
   netsh advfirewall firewall add rule name="MedStock" dir=in action=allow protocol=TCP localport=8000 profile=private
   schtasks /create /tn MedStock /sc onstart /ru YOURUSER /rp * /tr D:\path\medstock\scripts\start_medstock.bat
   schtasks /create /tn MedStockBackup /sc daily /st 14:00 /ru YOURUSER /rp * /tr D:\path\medstock\scripts\backup.bat
   ```
   `backup.bat` runs `backup.py` with the second-drive folder and writes a log. In Task Scheduler, turn off "Stop the task if it runs longer than 3 days" for MedStock.
6. Stop the PC from sleeping.
7. Remote access: Tailscale's free plan is for non-commercial use, so don't use it here. Use NetBird's free plan (check its current terms and limits first). Never forward a router port.
8. Show the last backup time on the Owner dashboard and warn after 2 days.
9. Write `docs/SHOP_SETUP.md`, including how to update: back up, stop, pull, install, migrate, start.

## Done when
- [ ] After a restart, a phone on Wi-Fi opens the app with styling.
- [ ] A remote device connects over the private network.
- [ ] A backup appears daily on the second drive and a restore test passes.
- [ ] Five people can post invoices at once with no errors.

## Tests
Old tests pass with `DEBUG=False`; dashboard backup warning.
