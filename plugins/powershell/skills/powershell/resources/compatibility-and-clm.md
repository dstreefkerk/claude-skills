# PS5.1 vs PS7+ Compatibility and Constrained Language Mode

## PS5.1 vs PS7+ Compatibility

When targeting both editions, **use the PS5.1-compatible form** and annotate PS7-only features.

| Feature | PS5.1 | PS7+ | Portable Alternative |
|---|---|---|---|
| `??` null coalescing | ✗ | ✓ | `if ($null -ne $x) { $x } else { $d }` |
| `??=` null assignment | ✗ | ✓ | `if ($null -eq $x) { $x = $d }` |
| `? :` ternary | ✗ | ✓ | `if (...) { x } else { y }` |
| `&&` / `\|\|` pipeline chains | ✗ | ✓ | Separate if statements |
| `ForEach-Object -Parallel` | ✗ | ✓ | Sequential `foreach` |
| `$IsWindows` / `$IsLinux` | ✗ | ✓ (PS6+) | `$Env:OS -eq 'Windows_NT'` |
| `Split-Path -LeafBase` | ✗ | ✓ | `[IO.Path]::GetFileNameWithoutExtension($p)` |
| `-AsHashtable` (ConvertFrom-Json) | ✗ | ✓ (PS6+) | `.PSObject.Properties` iteration |
| `Get-Error` | ✗ | ✓ | `$Error[0] \| Select-Object *` |
| `utf8` encoding meaning | WITH BOM | WITHOUT BOM | `[System.IO.File]::WriteAllText()` with `UTF8Encoding($false)` (FullLanguage only) |
| `-Encoding utf8NoBOM` | ✗ | ✓ (PS6+) | As above; no cmdlet-only option in PS5.1 |
| Reading a BOM-less `.ps1` | ANSI (system code page) | UTF-8 | Save scripts with non-ASCII text as UTF-8 with BOM |
| `$PSNativeCommandUseErrorActionPreference` | ✗ | ✓ (PS7.3+) | Always check `$LASTEXITCODE` manually |

### File encoding — the PS5.1 / PS7+ trap

```powershell
# In PS5.1: -Encoding utf8 writes UTF-8 WITH BOM (0xEF 0xBB 0xBF prefix)
# In PS7+:  -Encoding utf8 writes UTF-8 WITHOUT BOM
# This silently breaks files consumed by tools that hate BOM (Linux, JSON parsers, etc.)
# PS5.1 defaults with no -Encoding: Out-File and > / >> write UTF-16LE;
# Set-Content and Add-Content write ANSI (system code page). PS6+ defaults to UTF-8 without BOM.

# ✅ PS7+ only — PS5.1 has no utf8NoBOM value and fails with a parameter binding error:
Set-Content -Path $path -Value $content -Encoding utf8NoBOM

# ✅ Portable (PS5.1 and PS7+): UTF-8 without BOM via .NET
# - Use a full path: .NET resolves relative paths against the process directory, not $PWD
# - Joins array content with newlines and adds no trailing newline
# - FullLanguage only: blocked under CLM
$text = $content -join [Environment]::NewLine
[System.IO.File]::WriteAllText($fullPath, $text, [System.Text.UTF8Encoding]::new($false))
```

If the script may run on PS5.1 under CLM, neither option is available: no cmdlet in PS5.1 writes UTF-8
without a BOM. Write with `-Encoding utf8` (BOM) and make sure the consumer accepts it, or flag the gap to the user.

### Script file encoding — the opposite case

The rule above is for files a script *writes*. The `.ps1`/`.psm1`/`.psd1` file itself is different: PS5.1
reads a BOM-less script as ANSI (the system code page), so any non-ASCII character (accented names,
Cyrillic, `–`, `“`, `✓`) is garbled and can cause parser errors. PS7+ reads BOM-less scripts as UTF-8.

- Script contains only ASCII: encoding does not matter.
- Script contains non-ASCII and may run on PS5.1: save as UTF-8 **with** BOM. This is Microsoft's
  advice in `about_Character_Encoding`.
- Script runs only on PS7+ on Linux/macOS: a BOM can cause problems on Unix-like platforms, so
  BOM-less UTF-8 is the better choice there.
- PSScriptAnalyzer rule `PSUseBOMForUnicodeEncodedFile` flags this.

### Version-gating code

```powershell
if ($PSVersionTable.PSVersion.Major -ge 7) {
    # PS7+ specific code
} else {
    # PS5.1 fallback
}

# Cross-platform OS check (portable):
# Don't name it $isWindows: variable names are case-insensitive, so in PS6+ that targets the
# automatic $IsWindows. The assignment fails ("Cannot overwrite variable IsWindows because it
# is read-only or constant"). The error stops only that statement, so outside try/catch the script
# carries on using the built-in value. Never assign to automatic variables (about_Automatic_Variables).
$onWindows = $Env:OS -eq 'Windows_NT' -or $PSVersionTable.Platform -eq 'Win32NT'
```

### `String.Split()` behaviour change

`String.Split()` treats its argument differently between .NET Framework (PS 5.1) and .NET 5+ (PS 7+):

```powershell
"1111p2222q3333".Split('pq')
# PS 5.1: Splits on 'p' AND 'q' (treated as char[]) → "1111", "2222", "3333"
# PS 7+:  Splits on literal string "pq" (treated as string) → "1111p2222q3333" (no split!)

# ✅ Portable: Explicitly cast to char[] for consistent multi-character splitting
"1111p2222q3333".Split([char[]]'pq')   # Same behaviour on both versions: "1111", "2222", "3333"
```

### `$IsWindows` portability

`$IsWindows` does not exist in PS 5.1. It evaluates to `$null` (falsy), or throws under `Set-StrictMode`
(reading an unset variable is an error). The portable pattern checks the edition first, so `-or`
never reads `$IsWindows` on 5.1:

```powershell
# ✅ Portable: works on PS 5.1 (Desktop) and PS 7+ (Core/Windows)
if ($PSVersionTable.PSEdition -eq 'Desktop' -or $IsWindows) {
    $tempPath = $env:TEMP
}
elseif ($IsLinux -or $IsMacOS) {
    $tempPath = '/tmp'
}

# ❌ WRONG in PS 5.1 — $IsWindows is $null (falsy), so this always goes to else;
#    under Set-StrictMode it throws instead
if ($IsWindows) { ... }
```

### `Import-Module -UseWindowsPowerShell` (migration bridge only)

`Import-Module -UseWindowsPowerShell` (PS 7, Windows only) runs the module in a local background PS 5.1 process, using the same transport as PowerShell jobs. **This introduces serialization overhead** — complex objects come back as deserialized copies without their original methods. Simple values such as integers and dates keep their types.

Use this only as a temporary migration bridge, not a permanent solution.

### `ForEach-Object -Parallel` (PS7+ only)

```powershell
# $using: scope modifier is required to access outer variables in parallel blocks
$multiplier = 10
$results = 1..100 | ForEach-Object -Parallel {
    $_ * $using:multiplier   # $using: captures by value, not by reference
} -ThrottleLimit 10

# Modifications inside -Parallel do NOT propagate back to the outer scope
```

---

## Constrained Language Mode (CLM)

Enterprise environments using AppLocker or WDAC policies often run PowerShell in Constrained Language Mode. Many "best practice" patterns from FullLanguage mode break silently or with cryptic errors under CLM.

### Detect the current language mode

```powershell
$ExecutionContext.SessionState.LanguageMode
# Returns: FullLanguage | ConstrainedLanguage | RestrictedLanguage | NoLanguage
```

### What CLM blocks

| Blocked Pattern | Reason |
|---|---|
| `[SomeType]::new(...)` | Direct .NET constructors |
| `New-Object -TypeName SomeType` | Arbitrary type instantiation |
| `Add-Type` (any form) | Type compilation/loading |
| Method calls on unapproved types | Restricted method access |
| COM objects (`New-Object -ComObject`) | COM interop — only `Scripting.Dictionary`, `Scripting.FileSystemObject` and `VBScript.RegExp` are permitted |

### What CLM allows

- `[PSCustomObject]@{...}` — listed as allowed in `about_Language_Modes`, but the cast can fail with "Only core types are supported in this language mode". Test it under the real policy. If it fails, use `New-Object -TypeName PSObject -Property ([ordered]@{...})`, which works under CLM
- `[ordered]@{...}` — always safe
- Primitive type accelerators: `[int]`, `[string]`, `[bool]`, `[datetime]`, `[guid]`, `[timespan]`, `[version]`
- `[regex]` and `-match`, `-replace`, `-split`
- Core approved cmdlets (most `Get-*`, `Set-*`, `Write-*`, etc.)
- Standard array operations: `@()`, indexing, `-contains`, `-in`
- Property access (dot notation) on PSObjects and approved types

### CLM-safe alternatives for common patterns

```powershell
# ❌ CLM-UNSAFE: Generic List
$list = [System.Collections.Generic.List[PSObject]]::new()

# ✅ CLM-SAFE: Capture foreach output (also cleaner)
$list = @(foreach ($item in $source) {
    [PSCustomObject]@{ Name = $item.Name }
})

# If the [PSCustomObject] cast fails under your CLM policy, build the object with New-Object.
# Pass an [ordered] hashtable to keep property order (a plain @{} does not).
$list = @(foreach ($item in $source) {
    New-Object -TypeName PSObject -Property ([ordered]@{ Name = $item.Name })
})

# ❌ CLM-UNSAFE: ArrayList is not an allowed type either (::new() and New-Object both fail)
$list = [System.Collections.ArrayList]::new()
```

```powershell
# ❌ CLM-UNSAFE: Add-Type + HttpUtility
Add-Type -AssemblyName System.Web
$safe = [System.Web.HttpUtility]::HtmlEncode($value)

# ✅ CLM-SAFE: Manual regex replace (covers all 5 HTML special chars)
$safe = $value -replace '&', '&amp;' -replace '<', '&lt;' -replace '>', '&gt;' `
               -replace '"', '&quot;' -replace "'", '&#39;'
```

```powershell
# ❌ CLM-UNSAFE: ErrorRecord constructor
$rec = [System.Management.Automation.ErrorRecord]::new($ex, 'Id', $cat, $target)

# ✅ CLM-SAFE: Write-Error with parameters
Write-Error -Message $ex.Message -Category $cat -ErrorId 'Id' -TargetObject $target
```

```powershell
# ❌ CLM-UNSAFE: Split-Path -LeafBase (PS7+) and [IO.Path]
[System.IO.Path]::GetFileNameWithoutExtension($path)

# ✅ CLM-SAFE: String manipulation
(Split-Path -Path $path -Leaf) -replace '\.[^.]+$', ''
```
