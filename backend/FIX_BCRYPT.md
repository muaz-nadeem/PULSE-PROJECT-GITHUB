# Bcrypt Compatibility Fix

## Issue
- `bcrypt 5.0.0` is incompatible with `passlib 1.7.4`
- Error: `AttributeError: module 'bcrypt' has no attribute '__about__'`

## Solution Applied
- Downgraded `bcrypt` to version `4.0.1` (compatible with passlib)
- Added password truncation for bcrypt's 72-byte limit

## If You Need to Reinstall

If you still see the error, reinstall bcrypt:

```bash
cd backend
.\venv\Scripts\Activate.ps1
pip install bcrypt==4.0.1 --force-reinstall
```

Or reinstall all dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

## Verify Fix

After restarting the server, try signing up again. The error should be resolved.


