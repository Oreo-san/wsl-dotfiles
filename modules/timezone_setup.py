"""Set the WSL timezone using IP geolocation (ip-api.com — free, no key needed)."""

import json
import subprocess
import urllib.request


class TimezoneSetup:
    def __init__(self, log, wsl):
        self.log = log
        self.wsl = wsl

    def run(self) -> None:
        timezone = self._detect_timezone()
        if timezone:
            self._apply_timezone(timezone)
        else:
            self.log.warn(
                "Could not auto-detect timezone.\n"
                "  Set it manually inside WSL: sudo timedatectl set-timezone Asia/Kolkata"
            )

    # ── Detection ─────────────────────────────────────────────────────────────

    def _detect_timezone(self) -> str:
        """Try ip-api.com first, then fall back to Windows PowerShell TZ mapping."""
        tz = self._from_ip_api()
        if tz:
            return tz

        self.log.warn("ip-api.com lookup failed — trying Windows timezone mapping ...")
        return self._from_windows_tz()

    def _from_ip_api(self) -> str:
        """Use ip-api.com to get the IANA timezone from the machine's public IP (free)."""
        try:
            url = "http://ip-api.com/json?fields=timezone,city,country"
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = json.loads(resp.read())
            tz = data.get("timezone", "")
            if tz:
                city    = data.get("city", "?")
                country = data.get("country", "?")
                self.log.success(f"Detected timezone: {tz}  ({city}, {country})")
                return tz
        except Exception as e:
            self.log.warn(f"ip-api.com error: {e}")
        return ""

    def _from_windows_tz(self) -> str:
        """Read the Windows timezone and map it to an IANA name."""
        try:
            result = subprocess.run(
                ["powershell", "-Command", "(Get-TimeZone).Id"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            win_tz = result.stdout.strip()
            if not win_tz:
                return ""

            iana = _WINDOWS_TO_IANA.get(win_tz, "")
            if iana:
                self.log.success(f"Windows TZ '{win_tz}' → {iana}")
            else:
                self.log.warn(f"No IANA mapping found for Windows TZ '{win_tz}'")
            return iana
        except Exception as e:
            self.log.warn(f"PowerShell TZ lookup failed: {e}")
        return ""

    # ── Apply ─────────────────────────────────────────────────────────────────

    def _apply_timezone(self, timezone: str) -> None:
        self.log.step(f"Setting WSL timezone to {timezone} ...")
        result = self.wsl.run(f"sudo timedatectl set-timezone {timezone!r}")
        if result.returncode == 0:
            self.log.success(f"Timezone set to {timezone}")
        else:
            self.log.error(f"timedatectl failed: {result.stderr}")


# ── Windows TZ ID → IANA mapping (extend as needed) ──────────────────────────
_WINDOWS_TO_IANA = {
    "India Standard Time":            "Asia/Kolkata",
    "UTC":                            "UTC",
    "Eastern Standard Time":          "America/New_York",
    "Eastern Summer Time":            "America/New_York",
    "US Eastern Standard Time":       "America/Indianapolis",
    "Central Standard Time":          "America/Chicago",
    "Mountain Standard Time":         "America/Denver",
    "Pacific Standard Time":          "America/Los_Angeles",
    "Alaskan Standard Time":          "America/Anchorage",
    "Hawaiian Standard Time":         "Pacific/Honolulu",
    "GMT Standard Time":              "Europe/London",
    "British Summer Time":            "Europe/London",
    "Romance Standard Time":          "Europe/Paris",
    "Central European Standard Time": "Europe/Berlin",
    "W. Europe Standard Time":        "Europe/Amsterdam",
    "E. Europe Standard Time":        "Asia/Nicosia",
    "Russia Time Zone 3":             "Europe/Moscow",
    "Russian Standard Time":          "Europe/Moscow",
    "Arab Standard Time":             "Asia/Riyadh",
    "Arabian Standard Time":          "Asia/Dubai",
    "Pakistan Standard Time":         "Asia/Karachi",
    "Bangladesh Standard Time":       "Asia/Dhaka",
    "SE Asia Standard Time":          "Asia/Bangkok",
    "Singapore Standard Time":        "Asia/Singapore",
    "China Standard Time":            "Asia/Shanghai",
    "Tokyo Standard Time":            "Asia/Tokyo",
    "Korea Standard Time":            "Asia/Seoul",
    "AUS Eastern Standard Time":      "Australia/Sydney",
    "E. Australia Standard Time":     "Australia/Brisbane",
    "New Zealand Standard Time":      "Pacific/Auckland",
    "Argentina Standard Time":        "America/Buenos_Aires",
    "Brazil/East":                    "America/Sao_Paulo",
    "SA Eastern Standard Time":       "America/Fortaleza",
}
