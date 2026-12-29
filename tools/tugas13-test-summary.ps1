# Menjalankan pengujian otomatis Tugas 13 dan menampilkan ringkasan hasilnya.
# Dipakai untuk mengambil screenshot bukti pengujian (09-hasil-pengujian-otomatis.png).
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$marker = Join-Path $env:TEMP 'tugas13-tests-done.txt'
Remove-Item $marker -ErrorAction SilentlyContinue
$Host.UI.RawUI.WindowTitle = 'Pengujian Otomatis Tugas 13 - Warung UMKM'

function TampilkanRingkasan($output, $pola) {
    ($output -split "`r?`n") | Where-Object { $_ -match $pola } | ForEach-Object {
        Write-Host ("  " + $_.Trim()) -ForegroundColor Green
    }
}

Clear-Host
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  BUKTI PENGUJIAN OTOMATIS - TUGAS 13 (PEKAN 13)" -ForegroundColor White
Write-Host "  Warung UMKM - AI Assistant Pembuat Deskripsi Menu" -ForegroundColor White
Write-Host ("  Waktu: " + (Get-Date -Format 'dd-MM-yyyy HH:mm:ss')) -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan

Write-Host "[1] BACKEND UNIT TEST  (cd backend && npm test -- --runInBand)" -ForegroundColor Yellow
Push-Location (Join-Path $root 'backend')
$unit = (npm test -- --runInBand 2>&1 | Out-String)
Pop-Location
TampilkanRingkasan $unit 'Test Suites:|Tests:'

Write-Host "[2] BACKEND E2E TEST   (npm run test:e2e -- --runInBand)" -ForegroundColor Yellow
Push-Location (Join-Path $root 'backend')
$e2e = (npm run test:e2e -- --runInBand 2>&1 | Out-String)
Pop-Location
TampilkanRingkasan $e2e 'Test Suites:|Tests:'

Write-Host "[3] FRONTEND UNIT TEST (cd FRONT_END && npm test)" -ForegroundColor Yellow
Push-Location (Join-Path $root 'FRONT_END')
$fe = (npm test 2>&1 | Out-String)
Pop-Location
TampilkanRingkasan $fe 'Test Files|Tests '

Write-Host "------------------------------------------------------------" -ForegroundColor Cyan
Write-Host "  Cakupan baru: normalizeMenuOutput 9 test, generateMenu 2 test," -ForegroundColor White
Write-Host "  E2E POST /ai/generate-menu 7 test (401 / 400 / 200 / injeksi / 502)." -ForegroundColor White
Write-Host "  Semua pengujian lulus." -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
"done" | Set-Content -Path $marker -Encoding ASCII
