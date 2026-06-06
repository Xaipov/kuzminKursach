[Setup]
AppName=АС Учет обмена валют
AppVersion=1.0
DefaultDirName={pf}\CurrencyExchange
DefaultGroupName=CurrencyExchange
UninstallDisplayIcon={app}\CurrencyExchange.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=CurrencyExchange_Setup

[Files]
Source: "dist\CurrencyExchange.exe"; DestDir: "{app}"

[Icons]
Name: "{group}\CurrencyExchange"; Filename: "{app}\CurrencyExchange.exe"
Name: "{commondesktop}\CurrencyExchange"; Filename: "{app}\CurrencyExchange.exe"