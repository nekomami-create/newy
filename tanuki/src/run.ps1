# model.py を Blender(画面なし)で動かし、ログの END まで待つ。例: .\run.ps1 model.py '{"spp":48}'
param([string]$Model = 'model.py', [string]$Json = '{}', [int]$Wait = 110)
$m = (Resolve-Path $Model).Path; $a = $Json | ConvertFrom-Json; $out = if ($a.out) { $a.out } else { Join-Path $PSScriptRoot 'renders' }; $log = Join-Path $out 'blender.log'
$b = @("$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe") + @(Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object FullName) + @((Get-Command blender -ErrorAction SilentlyContinue).Source) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $b) { throw 'Blender が見つかりません' }
Remove-Item $log -ErrorAction SilentlyContinue
Start-Process $b -WindowStyle Hidden -ArgumentList "-b --factory-startup -P `"$m`" -- `"$($Json.Replace('"','\"'))`""
for ($i = 0; $i -lt $Wait; $i++) { Start-Sleep 1; if ((Test-Path $log) -and (Select-String -Path $log -Pattern 's END' -Quiet)) { break } }
if (Test-Path $log) { Get-Content $log -Encoding utf8 } else { 'ログなし: Blender が起動していない' }
if ($i -ge $Wait) { "まだ END が出ていない ($Wait 秒)" }
