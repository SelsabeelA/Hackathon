param([string]$TextFile, [string]$OutWav, [int]$Rate = 1)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.Rate = $Rate
$s.SetOutputToWaveFile($OutWav)
$s.Speak([System.IO.File]::ReadAllText($TextFile))
$s.Dispose()
