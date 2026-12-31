# Run in a fresh hosted Windows VM. Use only the public release, no local build.
param(
    [Parameter(Mandatory)][ValidateSet('arm64','x64')][string] $Architecture,
    [Parameter(Mandatory)][ValidateSet('windows-11-arm','windows-2025')][string] $Image
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
if ($env:TEST_HOST -ne 'github-hosted') { throw 'Requires an isolated GitHub-hosted test VM.' }
$evidence = (New-Item -ItemType Directory -Path evidence -Force).FullName
function Report([string] $line) {
    Write-Host $line
    Add-Content -Path "$evidence/report.txt" -Value $line -Encoding utf8
}
$os = Get-CimInstance Win32_OperatingSystem
$machine = [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString()
Report "$($os.Caption) $($os.Version) build=$($os.BuildNumber) ProductType=$($os.ProductType) OS=$machine package=$Architecture"
Report "Image=$env:ImageOS $env:ImageVersion interactive=$([Environment]::UserInteractive) session=$([Diagnostics.Process]::GetCurrentProcess().SessionId)"
if ($Image -eq 'windows-11-arm') {
    if ($os.ProductType -ne 1 -or $os.Caption -notmatch 'Windows 11' -or $machine -ne 'Arm64') { throw 'Unexpected Windows 11 client image' }
} elseif ($machine -ne 'X64' -or $os.ProductType -ne 3) { throw 'Unexpected Server x64 image' }
$hash = @{
    x64   = 'ef07459682a5c15e2d77799ef0f13dc212c4e2dc89f31d4c0628d212a5282644'
    arm64 = 'd98b231ebb6a51c78c9df91305f7a235f8167ad1cbcc8db64e403f44ab29fd74'
}
$url = "https://github.com/boblee0717/springleaf-calendar/releases/download/v2.3.2/SpringLeaf-Windows-$Architecture.zip"
$zip = Join-Path $env:RUNNER_TEMP 'calendar.zip'
$folder = Join-Path $env:RUNNER_TEMP '测试 画历'
Report "GET $url"
Invoke-WebRequest -Uri $url -OutFile $zip -MaximumRetryCount 2
$digest = (Get-FileHash $zip -Algorithm SHA256).Hash
if ($digest -ne $hash[$Architecture]) { throw 'Unexpected ZIP digest' }
Report "PASS downloaded $((Get-Item $zip).Length) bytes SHA256=$digest"
Expand-Archive -LiteralPath $zip -DestinationPath $folder
$files = @(Get-ChildItem -LiteralPath $folder -Recurse -File -Filter '*.exe')
if ($files.Count -ne 1 -or $files[0].Name -ne '朝夕画历.exe') { throw 'Missing or unexpected EXE' }
$exe = $files[0].FullName
Report "EXE $($files[0].Name) $($files[0].VersionInfo.FileVersion) size=$($files[0].Length)"
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class LeafWindow {
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string cls, IntPtr title);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern IntPtr GetDlgItem(IntPtr h, int id);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, int msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, int msg, int w, int l);
    [DllImport("user32.dll")] public static extern IntPtr GetDC(IntPtr h);
    [DllImport("user32.dll")] public static extern int ReleaseDC(IntPtr h, IntPtr dc);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, [Out] int[] rect);
    [DllImport("gdi32.dll")] public static extern bool BitBlt(IntPtr dst, int x, int y, int w, int h, IntPtr src, int sx, int sy, uint op);
    public static uint Owner(IntPtr h) { uint pid; GetWindowThreadProcessId(h, out pid); return pid; }
    static IntPtr Control(IntPtr h, int id) {
        var target = GetDlgItem(h, id);
        if (target == IntPtr.Zero || !IsWindowVisible(target)) throw new Exception("Missing control "+id);
        return target;
    }
    static long Send(IntPtr h, int msg, int w, IntPtr l) {
        IntPtr result;
        if (SendMessageTimeout(h, msg, (IntPtr)w, l, 2, 10000, out result)==IntPtr.Zero) throw new Exception("Window did not respond to "+msg);
        return result.ToInt64();
    }
    public static string Text(IntPtr h, int id) {
        var p = Marshal.AllocHGlobal(2048);
        try {
            var len = Send(Control(h,id), 13, 1024, p);
            return Marshal.PtrToStringUni(p,(int)len);
        } finally { Marshal.FreeHGlobal(p); }
    }
    public static void Click(IntPtr h, int id) { Send(Control(h,id), 245, 0, IntPtr.Zero); }
    public static void Notify(IntPtr h, int msg, int w) { Send(h,msg,w,IntPtr.Zero); }
}
'@
function Wait-Window([string] $class, $process) {
    $deadline = [datetime]::UtcNow.AddSeconds(35)
    do {
        if ($process -and $process.HasExited) { throw "Exited before window creation, code $($process.ExitCode)" }
        $h = [LeafWindow]::FindWindow($class, [IntPtr]::Zero)
        if ($h -ne [IntPtr]::Zero -and [LeafWindow]::IsWindowVisible($h)) {
            $ownerId = [LeafWindow]::Owner($h)
            if ($process -and $ownerId -ne $process.Id) { throw 'Wrong process' }
            if ((Get-Process -Id $ownerId).Path -ne $exe) { throw 'Wrong EXE path' }
            Report "PASS visible $class pid=$ownerId"
            return $h
        }
        Start-Sleep -Milliseconds 150
    } while ([datetime]::UtcNow -lt $deadline)
    if ($process) { $process.Refresh(); Report "Main window title $($process.MainWindowTitle)" }
    throw "Timed out waiting for $class"
}
function Check-Date([IntPtr] $h, [int] $offset = 0) {
    $actual = [LeafWindow]::Text($h,106)
    $expected = [datetime]::Today.AddDays($offset).ToString('yyyy 年 MM 月 dd 日',[cultureinfo]::InvariantCulture)
    if ($actual -ne $expected) { throw "Date $actual expected $expected" }
    Report "PASS date $actual offset=$offset"
}
function Check-Theme([IntPtr] $h, [string] $label) {
    $actual = [LeafWindow]::Text($h,117)
    if ($actual -ne $label) { throw "Theme label $actual expected $label" }
    Report "PASS theme $actual"
}
# Capture only this application's client area; the desktop is never recorded.
function Save-Frame([IntPtr] $h, [string] $name) {
    Start-Sleep -Milliseconds 800
    $rect = [int[]]::new(4)
    if (![LeafWindow]::GetClientRect($h,$rect) -or $rect[2] -lt 320 -or $rect[3] -lt 200) { throw "Invalid dimensions $rect" }
    $w = $rect[2]; $height = $rect[3]
    $pic = [Drawing.Bitmap]::new($w,$height)
    try {
        foreach ($method in @('window','client')) {
            $g = [Drawing.Graphics]::FromImage($pic)
            $dest = $g.GetHdc()
            try {
                if ($method -eq 'window') {
                    $ok = [LeafWindow]::PrintWindow($h,$dest,3)
                } else {
                    $src = [LeafWindow]::GetDC($h)
                    try { $ok = [LeafWindow]::BitBlt($dest,0,0,$w,$height,$src,0,0,0x00CC0020) }
                    finally { [void][LeafWindow]::ReleaseDC($h,$src) }
                }
            } finally { $g.ReleaseHdc($dest); $g.Dispose() }
            $colors = [Collections.Generic.HashSet[int]]::new()
            for ($y=8; $y -lt $height*0.58; $y+=11) {
                for ($x=8; $x -lt $w; $x+=11) { [void]$colors.Add($pic.GetPixel($x,$y).ToArgb()) }
            }
            if ($ok -and $colors.Count -gt 60) {
                $pic.Save("$evidence/$name.png",[Drawing.Imaging.ImageFormat]::Png)
                Report "PASS $name $w x $height, $($colors.Count) sampled colors, capture=$method"
                return
            }
            Report "Capture $method returned $ok and $($colors.Count) sampled colors"
        }
        throw "Blank or unavailable client image $name"
    } finally { $pic.Dispose() }
}
function Start-Calendar {
    $script:app = Start-Process -FilePath $exe -WorkingDirectory $folder -PassThru
    $h = Wait-Window 'SpringLeafCalendarWindow.v2' $script:app
    Check-Date $h
    $v = [LeafWindow]::Text($h,126)
    if (!$v.Contains('2.3.2')) { throw "Unexpected version $v" }
    Report "PASS $v"
    return $h
}
function Close-Calendar([IntPtr] $h) {
    $posted = [LeafWindow]::PostMessage($h,0x10,0,0)
    $done = $app.WaitForExit(10000)
    Report "Main close event posted=$posted exited=$done code=$($app.ExitCode)"
    if (!$posted -or !$done -or $app.ExitCode -ne 0) { throw 'Window did not close cleanly' }
    Report 'PASS normal exit'
}
$app = $null
$saver = $null
$zone = (Get-TimeZone).Id
try {
    Report "Initial zone $zone"
    $main = Start-Calendar
    if ($zone -ne 'China Standard Time') {
        Set-TimeZone -Id 'China Standard Time'
        [TimeZoneInfo]::ClearCachedData()
        Report "Switched VM to $((Get-TimeZone).Id) at $([DateTime]::Now.ToString('o'))"
        Start-Sleep -Seconds 12
        Check-Date $main
    }
    Check-Theme $main '语录出处'
    Save-Frame $main 'first-open'
    [LeafWindow]::Click($main,107)
    Check-Date $main 1
    [LeafWindow]::Notify($main,0x218,18)
    Check-Date $main
    [LeafWindow]::Click($main,105)
    Check-Date $main -1
    [LeafWindow]::Notify($main,0x1e,0)
    Check-Date $main
    [LeafWindow]::Click($main,107)
    [LeafWindow]::Click($main,108)
    Check-Date $main
    [LeafWindow]::Click($main,123)
    Check-Theme $main '歌曲信息'
    Check-Date $main
    Save-Frame $main 'second-theme'
    [LeafWindow]::Click($main,110)
    $screen = Wait-Window 'SpringLeafScreenSaver' $null
    $saver = Get-Process -Id ([LeafWindow]::Owner($screen))
    # Retain the process handle before it exits so Get-Process can report its exit code.
    $saverHandle = $saver.SafeHandle
    if ($saverHandle.IsInvalid) { throw 'Could not retain saver process handle' }
    Save-Frame $screen 'saver'
    $posted = [LeafWindow]::PostMessage($screen,0x100,27,0)
    $done = $saver.WaitForExit(10000)
    Report "Saver Escape event posted=$posted exited=$done code=$($saver.ExitCode)"
    if (!$posted -or !$done -or $saver.ExitCode -ne 0) { throw 'Saver failed to exit cleanly' }
    Report 'PASS saver closed on Escape'
    Close-Calendar $main
    $main = Start-Calendar
    Check-Theme $main '歌曲信息'
    [LeafWindow]::Click($main,122)
    Check-Theme $main '语录出处'
    Check-Date $main
    Close-Calendar $main
    Report 'PASS published application opened twice and persisted the chosen theme'
} finally {
    if ((Get-TimeZone).Id -ne $zone) { Set-TimeZone -Id $zone }
    foreach ($child in @($app,$saver)) {
        if ($child -and !$child.HasExited) { $child.Kill() }
    }
}
