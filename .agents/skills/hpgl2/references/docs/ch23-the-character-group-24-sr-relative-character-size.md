# SR, Relative Character Size

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 325-328.

<!-- PDF page 325 -->

This command specifies the size of characters as a percentage of the
distance between P1 and P2. Use SR to establish relative character
size so that if the P1/P2 distance changes, the character size adjusts
to occupy the same relative amount of space.

         SR width height[;]

or

         SR [;]

                                 Functional
Parameter         Format         Range        Default

width             clamped real   –32768 to    0.75% of P2X–P1X
                                 32767

height            clamped real   –32768 to    1.5% of P2Y–P1Y
                                 32767

While the SR command is in effect (with or without parameters),
changes in P1 and P2 affect the size of characters in the currently
selected font.

-   No Parameters— Defaults the relative character width to 0.75%
     of the distance (P2X – P1X) and the height to 1.5% of the
     distance (P2Y – P1Y).
-   Width— Sets the character width to the specified percentage of
     the distance between the X-coordinates of P1 and P2. A negative
     width parameter mirrors labels in the right-to-left direction.

Note     Changing character size also changes the apparent stroke weight of
labels; the printer adjusts characters relative to changes in P1/P2. As
long as the aspect ratio remains the same with changes in P1/P2,
characters will have the same appearance relative to the new P1/P2
rectangle.

-   Height— Sets the character height to the specified percentage of
     the distance between the Y-coordinates of P1 and P2. A negative
     height parameter mirrors labels in the top-to-bottom direction.
<!-- PDF page 326 -->

The character size you specify with SR is a percentage of (P2X –
P1X) and (P2Y – P1Y). The printer calculates the actual character
width and height from the specified parameters as follows:

        actual width = (width parameter/100) x (P2X – P1X)

        actual height = (height parameter/100) x (P2Y – P1Y)

For example, suppose P1 and P2 are located at (–6956,–4388) and
(6956,4388), respectively. If you establish relative sizing and specify a
width of 2 and a height of 3.5, the printer determines the actual
character size as follows:

        width = || (2/100) x ( 6956 – (–6956) ) = 278.24 plu or
        0.695 cm

        height = (3.5/100) x (4388 – ( –4388) ) = 307.16 plu or
        0.768 cm

If you changed P1 and P2 settings to (100,100) and (5000,5000), but
did not change the SR parameters, the character size would change
as follows:

        width = (2/100) x (5000 – 100) = || 98 plu or 0.245 cm

        height = (3.5/100) x (5000 – 100) = 171.5 plu or 0.429 cm

Note that in most languages the width of a letter is typically less than
the height. If you set your characters to have a different “aspect ratio”,
they may look odd to your readers.

Note          Either negative SR parameters or switching the relative position of P1
and P2 produces mirror-images of labels. When P1 is in the lower
left and P2 is in the upper right, the SR command gives the same
mirroring results as the SI command. However, if you move P1 to the
right of P2, characters are mirrored right-to-left; when you move P1
above P2, characters are mirrored top-to-bottom. When both of these
situations occur (using negative parameters in the SR command
with an unusual P1/P2 position) double mirroring may result in either
direction, in which case the two inversions cancel, and lettering
appears normal.

An SR command remains in effect until another SR command is
executed, an SI command is executed, or the printer is initialized or
set to default conditions.
<!-- PDF page 327 -->

### Example: Using the SR Command

The following example first shows a label with a character size
relative to P1 and P2 (SR). Next, the locations of P1 and P2 are
changed; then, the character size percentages are specified. Notice
that the new character size has equal parameters of 2.5; because
the P1/P2 area is square, the resulting characters are square.

Table 23-51 Example: Using the SR Command
<Esc>E                  Reset the printer.
<Esc>%0B                Enter HP-GL/2 mode.

IN;                     Initialize HP-GL/2 mode.

SP1;                    Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.
IP-6956,-4388,          Move P1 to (-6956,-4388) and P2 to
6956,4388;              (6956,4388).

DT@;                    Specify “@” as the label terminator.

SR;PA0,2700;            Default the character size as a percentage
LBRELATIVE              of the P1/P2 rectangle, move the pen to
LABEL SIZE@;            (0,2700), and print “RELATIVE LABEL
SIZE.”

IP0,0,5500,5500;        Move P1 to (0,0) and P2 to (5500,5500),
PA0,2000;               then move the pen to (0,2000).

LBNEW P1 AND P2         Print “NEW P1 AND P2 CHANGE LABEL
CHANGE LABEL            SIZE.”
SIZE@;

PA0,1000;SR2.5,2.5;     Move to (0,1000) and set the character size
to 2.5% by 2.5% of the P1/P2 rectangle.

LBNEW SRm               Print “NEW SR INSTRUCTION” and send
INSTRUCTION@;CP         CP for Carriage Return/Line Feed.
;

LBCHANGES               Print “CHANGES LABEL SIZE.”
LABEL SIZE@;
<Esc>%0A                Enter the PCL mode.
<Esc>E                  Send a reset to end the job and eject the
page.
<!-- PDF page 328 -->

Figure 23-40

Table 23-52

Related Commands               Group

CP, Character Plot             The Character Group

SB, Scalable or Bitmap Fonts
DI, Absolute Direction

DR, Relative Direction

IP, Input P1 and P2

IR, Input Relative P1 and P2

SI, Absolute Character Size
