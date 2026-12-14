# ES, Extra Space

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 295-297.

<!-- PDF page 295 -->

This command adjusts space between characters and lines of labels
without affecting character size.

           ES width[,height;]

or

           ES [;]

 Parameter          Format             Functional Range        Default

 width              clamped real       –32768 to 32767         0

 height             clamped real       –32768 to 32767         0

The printer interprets the parameters as follows:

-     No Parameters— Defaults the spaces and lines between
       characters to no extra space. Equivalent to (ES0,0).
-     Width— Specifies an increase (positive number) or decrease
       (negative number) in the space between characters. For
       maximum legibility, do not specify more than one extra space
       or subtract more than half a space.
-     Height— Specifies an increase (positive number) or decrease
       (negative number) in the space between lines. For maximum
       legibility, do not specify more than two extra lines, or subtract
       more than half a line.
An ES command remains in effect until another ES command is
executed, or until the printer is initialized or set to default conditions.

Table 23-26 Example: Using the ES Command
 <Esc>E                      Reset the printer.
 <Esc>%0B                    Enter HP-GL/2 mode.

 IN;                         Initialize HP-GL/2 mode.
 SP1;                        Select pen number 1. Even though there is
                             no physical pen, the SP command must be
                             used to enable printing.
<!-- PDF page 296 -->

Table 23-26 Example: Using the ES Command (continued)

PA2500,3200;           Specify absolute plotting and move to
SI.187,.269;           (2500,3200); specify a relative character
                       size of .187 cm wide by .269 cm high.

DT#;ES;                Define the “#” character as the label
                       terminator and set the extra space setting
                       to default (no extra space).

LBES; CAUSES#;         Print “ES; CAUSES”.

CP;LBTHIS              Send a CP command as a CR-LF and print
SPACING.#;             “THIS SPACING.”

PA2500,2500;           Move to (2500,2500).

ES-.1,-.25;            Decrease the inter-character spacing by .1
LBES-.1,-.25;          and the inter-line spacing by .25; print
CAUSES#;               “ES-.1,-.25; CAUSES”.

CP;LBTHIS              Send CP in place of CR-LF and print “THIS
SPACING.#;             SPACING.”

PA2500,1800;           Move to (2500,1800).
ES.2,.25;LBES.2,.25;   Increase the inter-character spacing by .2
CAUSES#;               and the inter-line spacing by .25 of the
                       Space control code; print “ES.2,.25;
                       CAUSES”.

CP;LBTHIS              Send CP in place of CR-LF and print “THIS
SPACING.#;             SPACING.”
<Esc>%0A               Enter the PCL mode.
<Esc>E                 Send a reset to end the job and eject the
                       page.
<!-- PDF page 297 -->

     Table 23-27

     Related Commands     Group

     CP, Character Plot   The Character Group

     LB, Label
