# LB, Label

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 303-305.

<!-- PDF page 303 -->

This command prints text using the currently defined font. Use LB to
annotate drawings or create text-only charts.

             LB text . . . text label terminator

    Parameter          Format           Functional Range    Default

    text . . . text    character        any character(s)    no default

The LB command includes an automatic pen down function. When
the command is completed, the original pen up/down status is
restored.

-       text . . . text— ASCII characters. are drawn using the currently
         selected font. (Refer to AD, SA, SD, and SS commands for details
         on specifying and selecting fonts.)
         You can include non-printing characters such as the Carriage
         Return (CR, decimal code 13) and Line Feed (LF, decimal code
         10). These characters invoke the specified function, but are not
         drawn. Refer to Appendixes A and B of the PCL 5 Comparison
         Guide for a list of ASCII characters.

         The label begins at the current pen location, (unless altered by
         LO). After each character is drawn, the pen location is updated
         to be the next character origin. (Refer to “Working With the
         Character Cell” earlier in the chapter.)
<!-- PDF page 304 -->

-    Label Terminator— Terminates the LB command. You must use
      the special label terminator (refer to the DT command) to tell the
      printer to exit the label mode. If you do not use the label
      terminator, everything following the LB mnemonic is printed in the
      label, including other commands. The default label terminator is
      the non-printing end-of-text character ETX (decimal code 3). You
      can define a different terminator using the DT command.

Table 23-32 Example: Printing Text with the LB Command
<Esc>E                    Reset the printer.
<Esc>%0B                  Enter HP-GL/2 mode.

IN;                       Initialize HP-GL/2 mode.

SP1;                      Select pen number 1. Even though there is
                          no physical pen, the SP command must be
                          used to enable printing.
PA2500,2500;              Move to absolute location (2500,2500).

DT*;                      Specify the asterisk (*) as the label
                          terminator.

SD1,21,2,1,4,25,5,0,      Designate the 25-point Univers Bold font as
6,3,7,4148;SS;            the standard font and select it.

LBThis is a Label.*;      Prints “This is a Label.” in the currently
                          selected font.
<Esc>%0A                  Enter the PCL mode.
<Esc>E                    Send a reset to end the job and eject the
                          page.

Figure 23-32
<!-- PDF page 305 -->

     Table 23-33

     Related Commands                Group

     AD, Alternate Font Definition   The Character Group
     CP, Character Plot

     DI, Absolute Direction

     DR, Relative Direction

     DT, Define Label Terminator

     DV, Define Variable Text Path

     ES, Extra Space

     FI, Select Primary Font

     FN, Select Secondary Font

     LO, Label Origin

     SA, Select Alternate Font
     SB, Scalable or Bitmap Fonts

     SD, Standard Font Definition

     SI, Absolute Character Size

     SL, Character Slant

     SR, Relative Character Size

     SS, Select Standard Font
     TD, Transparent Data
