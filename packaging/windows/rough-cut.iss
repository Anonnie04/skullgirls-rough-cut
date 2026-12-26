#ifndef AppVersion
  #define AppVersion "0.1.0-preview.11"
#endif
#ifndef PayloadDir
  #error PayloadDir is required
#endif
#ifndef ReleaseDir
  #error ReleaseDir is required
#endif

[Setup]
AppId={{3EB84B69-2035-42FB-AD01-A47A83C114D9}
AppName=Skullgirls Rough Cut
AppVersion={#AppVersion}
AppPublisher=Skullgirls Rough Cut contributors
AppPublisherURL=https://github.com/Anonnie04/skullgirls-rough-cut
DefaultDirName={localappdata}\Programs\Skullgirls Rough Cut
DefaultGroupName=Skullgirls Rough Cut
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64compatible
DisableProgramGroupPage=yes
OutputDir={#ReleaseDir}
OutputBaseFilename=Skullgirls-Rough-Cut-{#AppVersion}-windows-x64-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\skullgirls-main-menu.exe
SetupLogging=yes
CloseApplications=yes

[Files]
Source: "{#PayloadDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked

[Icons]
Name: "{group}\Skullgirls Rough Cut"; Filename: "{app}\skullgirls-main-menu.exe"; WorkingDir: "{app}"
Name: "{group}\Uninstall Skullgirls Rough Cut"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Skullgirls Rough Cut"; Filename: "{app}\skullgirls-main-menu.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\skullgirls-main-menu.exe"; Description: "Play Skullgirls Rough Cut"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{app}\game-data.ini"

[Code]
var
  DataPage: TInputDirWizardPage;

function MissingArchive(const Folder: String): String;
var
  Files: TArrayOfString;
  I: Integer;
begin
  Files := ['core.gfs', 'ui.gfs', 'ui-win.gfs', 'sprites.gfs',
    'characters-foits.gfs', 'characters-art.gfs', 'stages.gfs',
    'stages-textures.gfs', 'stages-textures2d.gfs'];
  Result := '';
  for I := 0 to GetArrayLength(Files) - 1 do
    if not FileExists(AddBackslash(Folder) + Files[I]) then begin
      Result := Files[I];
      Exit;
    end;
end;

function ValidateData: String;
var
  I: Integer;
  Missing, OriginalRoot, Destination: String;
begin
  Result := '';
  for I := 0 to 1 do begin
    Missing := MissingArchive(DataPage.Values[I]);
    if Missing <> '' then begin
      Result := 'Select the original data0' + IntToStr(I + 1) +
        ' folder. Required archive missing: ' + Missing;
      Exit;
    end;
  end;
  if CompareText(ExpandFileName(DataPage.Values[0]), ExpandFileName(DataPage.Values[1])) = 0 then begin
    Result := 'Select two different folders: data01 and data02.';
    Exit;
  end;
  Destination := AddBackslash(Lowercase(ExpandFileName(WizardDirValue)));
  for I := 0 to 1 do begin
    OriginalRoot := AddBackslash(Lowercase(ExtractFileDir(RemoveBackslash(ExpandFileName(DataPage.Values[I])))));
    if Pos(OriginalRoot, Destination) = 1 then begin
      Result := 'Install Rough Cut outside the original game folder.';
      Exit;
    end;
  end;
end;

procedure InitializeWizard;
var
  Steam, Original: String;
begin
  Original := '';
  if RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    Original := AddBackslash(Steam) + 'steamapps\common\Skullgirls';
  DataPage := CreateInputDirPage(wpSelectDir, 'Locate your original game data',
    'Choose data01 and data02 from your installed copy of Skullgirls.',
    'Rough Cut reads these folders in place. Keep them installed. No game assets are included in this download.',
    False, '');
  DataPage.Add('Original data01 folder:');
  DataPage.Add('Original data02 folder (used for play):');
  DataPage.Values[0] := ExpandConstant('{param:DATA01}');
  DataPage.Values[1] := ExpandConstant('{param:DATA02}');
  if DataPage.Values[0] = '' then
    DataPage.Values[0] := GetPreviousData('Data01', AddBackslash(Original) + 'data01');
  if DataPage.Values[1] = '' then
    DataPage.Values[1] := GetPreviousData('Data02', AddBackslash(Original) + 'data02');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Error: String;
begin
  Result := True;
  if CurPageID = DataPage.ID then begin
    Error := ValidateData;
    Result := Error = '';
    if not Result then SuppressibleMsgBox(Error, mbError, MB_OK, IDOK);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := ValidateData;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Lines: TArrayOfString;
begin
  if CurStep = ssPostInstall then begin
    Lines := ['[GameData]', 'Data01=' + ExpandFileName(DataPage.Values[0]),
      'Data02=' + ExpandFileName(DataPage.Values[1])];
    if not SaveStringsToUTF8File(ExpandConstant('{app}\game-data.ini'), Lines, False) then
      RaiseException('Could not save game-data.ini. Run Setup again.');
  end;
end;

procedure RegisterPreviousData(PreviousDataKey: Integer);
begin
  SetPreviousData(PreviousDataKey, 'Data01', DataPage.Values[0]);
  SetPreviousData(PreviousDataKey, 'Data02', DataPage.Values[1]);
end;
