# Enhancing Labels

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 252-255.

<!-- PDF page 252 -->

You can enhance your labels by changing such aspects as the
character size and slant, the space between characters and lines,
and the orientation and/or placement of the label on the page. To
effectively use these enhancements you should understand the
properties of the character cell. Refer to “Working with the Character
Cell” later in this chapter.

### Character Size and Slant

You can change the size of the characters using the Absolute
Character Size and the Relative Character Size (SI and SR)
commands. The Absolute Character Size (SI) command establishes
the nominal character width and CAP height in centimeters and
maintains this character size independent of the location of P1 and
P2 or the page size. The Relative Character Size (SR) establishes
the nominal character width and CAP height as a percentage of the
distance between P1 and P2. Subsequent changes in the location of
P1 and P2 cause the character size to change with the SR command.
Changing the character size changes the size of the CP (Character
Plot) cell and proportionally changes the line width used in labels
(refer to AD and SD).

Note          When the Shift In (SI) or Shift Out (SO) control codes are used to
select a font, the font size reverts to that font specified using the AD
or SD commands.

You can use the Character Slant (SL) command to slant the
characters at a specified angle in either direction from the left
vertical side of the CP (Character Plot) cell. The CP cell is
not altered.

### Character Spaces and Text Lines

You can use the Extra Space (ES) command to automatically
increase or decrease spaces between all characters or lines.
For example, ES can be used to increase space between every
character in a label such as, M E M O R A N D U M), or to
increase or decrease space between every line of text (such
as double-spacing).
<!-- PDF page 253 -->

       You can use the Character Plot (CP) command to move the pen a
       specific number of lines or spaces (character cells) from the current
       pen location. Use the CP command, for example, to indent a label a
       certain number of spaces.

       Label Orientation and Placement
       You can place your labels anywhere on the page in any orientation.
       The Absolute Direction (DI) command specifies the angle at which
       you want to print the characters, independent of the location of P1
       and P2. The Relative Direction (DR) command specifies the angle at
       which you want to print the characters as a function of the P1 and P2
       distance; thus when you change P1 and P2, the label angle changes
       to maintain the same orientation.

       The DI and DR commands allow you to print text at any angle with the
       letters in their normal side-by-side orientation.

       Figure 23-2 Label Orientation and Direction

Note   Bit map characters are always printed orthogonally to the page (refer
       to Figure 23-17). Scalable characters print in the direction specified.
<!-- PDF page 254 -->

The Define Variable Text Path (DV) command allows you to specify
the text path (right, left, up, or down) and the direction of Line Feeds
with respect to the text path.

Figure 23-3 Define Variable Text Path Command

The Label Origin (LO) command simplifies placing labels on a
drawing. Normally, the first character origin is the current pen location
when the Label command is issued. The LO command allows you to
specify that the label be centered and/or right- or left-justified from the
current pen location. For example, the following illustration shows four
centered lines of text.

Figure 23-4 Label Origin Command
<!-- PDF page 255 -->

     These lines use one (X,Y) coordinate pair, one LO command to
     center labels, and a Carriage Return and Line Feed after each
     line. Without this command, an alternative method would involve
     calculating the length of the line in CP (Character Plot) cells, dividing
     by two, and using the CP command to ‘Backspace’ the required
     number of cells. The LO command saves calculation, decreases
     the number of characters sent to the printer, and allows you to take
     advantage of proportional fonts when the character widths are not
     known to the software.

     Terminating Labels
     LB tells the printer to print every character following the command,
     rather than interpreting the characters as graphics commands. In
     order to allow the normal terminator, the semicolon (;), to be used in
     text, the command is defined so that you must use the special ‘print
     label terminator mode’ to tell the printer to once again interpret
     characters as graphics commands. (If the command had been
     defined otherwise, you wouldn’t be able to print semicolons in your
     text.)

     The default label terminator is the non-printing ASCII end-of-text
     character ETX (decimal code 3). You must use the label terminator,
     or the printer prints the rest of your file as text instead of executing
     the commands. You can change the label terminator using the Define
     Label Terminator (DT) command.
