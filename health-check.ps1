# Health check for local Resume Intelligence Suite services
$ErrorActionPreference = "Continue"

$checks = @(
    @{ Name = "Next.js frontend"; Url = "http://localhost:3000" },
    @{ Name = "Document summarizer"; Url = "http://localhost:8000/" },
    @{ Name = "Resume optimizer"; Url = "http://localhost:8080/docs" },
    @{ Name = "Chatbot"; Url = "http://localhost:8083/health" },
    @{ Name = "Skill gap analyzer"; Url = "http://localhost:8002/health" },
    @{ Name = "Interview service"; Url = "http://localhost:8081/health" }
)

Write-Host ""
Write-Host "Resume Intelligence Suite - health check" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ok = 0
$fail = 0

foreach ($c in $checks) {
    try {
        $response = Invoke-WebRequest -Uri $c.Url -UseBasicParsing -TimeoutSec 8
        if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 400) {
            Write-Host ("[OK]   {0} - {1} ({2})" -f $c.Name, $c.Url, $response.StatusCode) -ForegroundColor Green
            $ok++
        } else {
            Write-Host ("[WARN] {0} - HTTP {1}" -f $c.Name, $response.StatusCode) -ForegroundColor Yellow
            $fail++
        }
    } catch {
        Write-Host ("[FAIL] {0} - {1}" -f $c.Name, $c.Url) -ForegroundColor Red
        Write-Host ("       {0}" -f $_.Exception.Message) -ForegroundColor DarkRed
        $fail++
    }
}

Write-Host ""
Write-Host ("Result: {0} passed, {1} failed" -f $ok, $fail) -ForegroundColor Cyan
if ($fail -gt 0) { exit 1 }
