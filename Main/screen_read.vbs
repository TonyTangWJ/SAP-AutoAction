dim stopScript
dim SapGuiApp
dim sess

Set Wrp = WScript.CreateObject("SapROTWr.SapROTWrapper")
Set SapGui = Wrp.GetROTEntry ("SAPGUI")
If SapGui Is Nothing Then
  MsgBox "SAP Logon/SAP GUI for Windows must be started first (manually)"
  WScript.quit 0
End If
Set SapGuiApp = sapgui.GetScriptingEngine ' GuiApplication

set conn = SapGuiApp.Children(0)
set sess = conn.Children(0)
' or use InputBox to select one session? (see https://stackoverflow.com/questions/71624238/find-sap-gui-session-opened-for-given-sap-system)
set window = sess.ActiveWindow

' Connect the events to procedures
Call WScript.ConnectObject(sess,"sess_")
window.elementVisualizationMode = true ' this enables the connection of the Hit event to the connected method

' Endless loop until window is closed or user click a field > InputBox requests the end
stopScript = false
j = 1
Do While stopScript = false
  j = j + 1
  WScript.Sleep 200
Loop
Set sess = Nothing

Sub sess_Hit(Session, Component, InnerObject)
  input = inputbox("Enter to continue the script, Cancel/Escape to leave.", , component.Id)
  If input = "" Then
    stopScript = True
  End If
End Sub