on run argv
    set folderPath to item 1 of argv
    set cdCommand to "cd -- " & quoted form of folderPath
    tell application id "com.googlecode.iterm2"
        if (count of windows) is 0 then
            set destinationWindow to create window with default profile
            set destinationSession to current session of destinationWindow
        else
            tell current window
                set destinationTab to create tab with default profile
            end tell
            set destinationSession to current session of destinationTab
        end if
        tell destinationSession to write text cdCommand
        activate
    end tell
end run
