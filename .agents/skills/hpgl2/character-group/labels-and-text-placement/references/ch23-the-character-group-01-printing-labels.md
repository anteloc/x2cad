# Printing Labels

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 247-251.

<!-- PDF page 247 -->

Use the Label command (LB) to create text charts or to emphasize
areas of a diagram or graph that need special attention or
explanation. You can control almost all aspects of the label’s
appearance: its position, size, slant, spacing, and direction. All
labels are drawn using the font currently designated (refer to the
SD or AD commands) and selected for use (refer to the SS or SA
commands).

If you are using a font other than the default, use SD (Standard Font
Definition) or AD (Alternate Font Definition) commands to designate a
font that can be selected. Then, use the SS (Select Standard Font) or
SA (Select Alternate Font) commands to select the designated font.
You can follow the LB (Label) command with virtually any characters,
including non-printing control codes, such as a Line Feed or Carriage
Return.

Note     Symbol mode is a special case of a Label.

At the end of a label, you must use a special label terminator to
signify the end of text. The default terminator is the ASCII end-of-text
character ETX (decimal code 03), or you can define a terminator
using the DT command. Without the label terminator in place, your
printer continues to label your picture with all subsequent HP-GL/2
commands and parameters.

The following example demonstrates printing a simple label using the
SD command to designate a font, the SS command to select that font,
the DT command to define a label terminator, and the LB command to
print the label, including Carriage Returns and Line Feeds.
<!-- PDF page 248 -->

Note          In the examples in this chapter, the left column identifies the
command sequence data for the plot. If the label command text is too
wide for the column width, is it continued on a second line (which
might indicate a Carriage Return in the text). In actual use, the text
should be presented on one line, with no carriage-returns. If a
Carriage Return is required in the example, it is indicated as “CR-LF.”

Table 23-2   Example: Printing Labels
<Esc>E                    Reset the printer.
<Esc>%0B                  Enter HP-GL/2 mode.

IN;                       Initialize HP-GL/2 mode.

SP1;                      Select pen number 1. Even though there
                          is no physical pen, the SP command must
                          be used to enable printing.

PA1500,2500;              Specify absolute plotting and move to
                          (1500,2500).

SD1,21,2,1,4,25,          Designate the 25-point Univers Italic font
5,1,6,0,7,52;             as the standard font.
DT*,1;                    Define the asterisk character as the label
                          terminator (the 1 indicates the terminator
                          shouldn’t be printed).

SA;                       Select the alternate font for printing. Since
                          an alternate font hasn’t been designated,
                          the default 11.5-point Stick font is
                          selected.

LBThis is the             Print the first line of text, followed by two
Stick Font Default)       Carriage Returns and two Line Feed
CR-LF CR-LF *;            control codes. Notice how the asterisk
                          terminates the label.

SS;                       Select the standard font.

LBThis is Univers         Print the next line of text in the newly
Italic*;                  specified font.
<Esc>%0A                  Enter the PCL mode.
<Esc>E                    Send a reset to end the job and eject the
                          page.
<!-- PDF page 249 -->

Figure 23-1

### Moving to the Carriage Return Point

When you begin labeling, the current pen location is the Carriage
Return point (the beginning of your line of text is the point at which
the pen is “returned” when a Carriage Return control code is sent
to the printer). When the printer encounters a Character Plot (CP)
command, or a Carriage Return control code within a Label
command, the pen moves to the Carriage Return point, adjusted
up or down by any line feeds. (The Character Plot command is
described later in this chapter.)

The following commands update the Carriage Return point to the
current pen location:

Table 23-3    Commands Updating Carriage Return Point to
Current Location

Mnemonic                             Command Name1

AA                                   Arc Absolute

AR                                   Arc Relative
AT                                   Absolute Arc
                     (Three Point)

BZ                                   Bezier Absolute

BR                                   Bezier Relative

DF                                   Default Values

DI                                   Absolute Direction

DR                                   Relative Direction
<!-- PDF page 250 -->

Table 23-3    Commands Updating Carriage Return Point to
                Current Location (continued)

DV                                     Define Variable Text Path
IN                                     Initialize

LO                                     Label Origin

PA                                     Plot Absolute
PE                                     Polyline Encoded

PR                                     Plot Relative

RO                                     Rotate Coordinate System

RT                                     Relative Arc
                                       (Three Point)
1. A PD or PU command with parameters also updates the Carriage Return point.
   The CP command with a nonzero lines parameter updates the Carriage Return
   point’s vertical location.

The Label (LB) command does not update the Carriage Return point
to the current pen location, but continues labeling from the current
pen location. This feature allows you to issue several label commands
that write one long label and still use a Carriage Return to get to the
beginning of the entire label.

### Control Codes

You can effectively use the following control characters in labels. All
other control codes are ignored.

Table 23-4    Commands Updating Carriage Return Point to
                Current Location

Control Code                                 DecimalCode

Backspace                                    8

Horizontal tab                               9

Line feed                                    10

Carriage return                              13

Shift Out1                                   14
<!-- PDF page 251 -->

Table 23-4     Commands Updating Carriage Return Point to
                 Current Location (continued)

Shift In2                                      15
Space                                          32
1. Equivalent to Select Alternate Font (SA) command.
2. Equivalent to Select Standard Font (SS) command.
