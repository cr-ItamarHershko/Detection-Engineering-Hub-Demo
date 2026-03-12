rule detect_cobalt_strike_beacon
{
    meta:
        author = "Detection Engineering Team"
        description = "Detects Cobalt Strike beacon in memory"
        severity = "critical"
    strings:
        $s1 = "beacon.dll" ascii
        $s2 = "%02d/%02d/%02d %02d:%02d:%02d" ascii
        $s3 = "could not connect to pipe" ascii
    condition:
        2 of them
}

rule detect_suspicious_macro
{
    meta:
        author = "Detection Engineering Team"
        description = "Detects suspicious VBA macro patterns in Office documents"
        severity = "high"
    strings:
        $vba1 = "AutoOpen" ascii
        $vba2 = "Shell" ascii
        $vba3 = "WScript.Shell" ascii
        $vba4 = "powershell" ascii nocase
    condition:
        $vba1 and 2 of ($vba2, $vba3, $vba4)
}
