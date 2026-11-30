; Pergunta se cria o atalho na Área de Trabalho (só na primeira instalação)
!macro customInstall
  ${ifNot} ${isUpdated}
    IfSilent pular_atalho
    IfFileExists "$DESKTOP\Rush D4.lnk" pular_atalho
    MessageBox MB_YESNO|MB_ICONQUESTION "Criar um atalho do Rush D4 na Área de Trabalho?" IDNO pular_atalho
      CreateShortCut "$DESKTOP\Rush D4.lnk" "$INSTDIR\Rush D4.exe" "" "$INSTDIR\Rush D4.exe" 0
    pular_atalho:
  ${endIf}
!macroend

; Remove o atalho da Área de Trabalho ao desinstalar (seus dados e progresso ficam guardados)
!macro customUnInstall
  ${ifNot} ${isUpdated}
    Delete "$DESKTOP\Rush D4.lnk"
  ${endIf}
!macroend
