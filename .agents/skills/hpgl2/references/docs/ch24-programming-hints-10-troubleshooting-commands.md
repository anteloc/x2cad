# Troubleshooting Commands

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 24 "Programming Hints"; PDF pages 344-346.

<!-- PDF page 344 -->

### End-of-Line Wrap

The End-of-Line Wrap command defines the action that occurs when
a line of text reaches the right margin.
        <Esc>&s#C

        #     =0 - Enables End-of-Line Wrap
               1 - Disables End-of-Line Wrap

When end-of-line wrap is enabled, a character or space that moves
the cursor to the right of the right margin executes a CR-LF (prior to
the printing of the character or space).

When end-of-line wrap is disabled, a character or space that would
move the cursor to the right of the right margin may be clipped (refer
to Chapter 2). When a character is clipped, the cursor is set to the
right margin.

The primary use of this command is with display functions mode.

The factory default is end-of-line wrap disabled.

Example
To enable end-of-line wrap mode, send:
        <Esc>&s0C

### Display Functions Mode

The Display Functions Mode command allows all escape sequences
and control codes to be printed instead of being executed.
        <Esc> Y - Enables Display Functions Mode
        <Esc> Z - Disables Display Functions Mode
<!-- PDF page 345 -->

When the printer is in display functions mode, all control codes and
escape sequences are printed and not executed, with the following
exceptions:

-      CR is printed and executed as CR-LF.
    -          <Esc>Z is printed and executed.
Display functions mode instructs the printer to display rather than
execute the data it receives. The data is printed using the current
text area and selected font.

Note   To print characters 0, 7-15, and 27 in fonts which have printable
characters in these positions (such as PC-8), the printer must be in
Display Function Mode, or be given a Transparent Print command.

Example
To enable display functions mode, send:

<Esc>&s0C                Enables end-of-line wrap to prevent data
                     truncation.
<Esc>Y               Enable Display Functions Mode.
                     z

                     z

                     z

                     Data sent to the printer.

                     z

                     z

                     z
<Esc>Z               Disable Display Functions Mode.

Note   Most symbol sets do not have printable characters defined in the
control code decimal range 0 to 31 and 128 to 159. If a printable
character is not defined, a Space control code is printed while in
display functions mode. The PC symbol sets do have printable
characters defined in this range.
<!-- PDF page 346 -->

### Auto Continue Mode

Automatic error clearing (refer to the printer User’s Manual for a list of
clearable errors) can be achieved by setting Auto-Continue Mode to
ON, using the Operator Control Panel configuration menu. When
“Auto-Cont” is set to ON, the device displays a message for 10
seconds, and then attempts to continue printing the job. When
“Auto-Cont” mode is set to OFF, all errors cause the device to stop
printing.
