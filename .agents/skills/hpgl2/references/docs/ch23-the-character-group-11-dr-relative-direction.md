# DR, Relative Direction

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 281-288.

<!-- PDF page 281 -->

This command specifies the direction in which labels are drawn,
relative to the scaling points P1 and P2. Label direction is adjusted
when P1 and P2 change so that labels maintain the same relationship
to the scaled data. Use DR to change labeling direction when you are
labeling curves.

        DR run,rise[;]

or

        DR [;]

Table 23-18

 Parameter       Format      Functional Range         Default

 run             clamped     –32768 to 32767          1% of P2X–P1X
                 real

 rise            clamped     –32768 to 32767          0
                 real

The DR command updates the Carriage Return point to the current
location. While DR is in effect, with or without parameters, the label
direction is affected by changes in the location of P1 and P2. DR is
also affected by the Define Variable Text Path (DV) command. Refer
to the DI command earlier in this chapter for an explanation of this
interaction.

-   No Parameters— Defaults the label direction to relative and
     horizontal (parallel to the X-axis). Equivalent to (DR1,0).
-   Run— Specifies a percentage of the distance between P1X and
     P2X.
-   Rise— Specifies a percentage of the distance between P1Y and
     P2Y.
<!-- PDF page 282 -->

You define the parameters of run and rise as shown in the following
illustration:

Figure 23-21Rise and Run Parameters

With the DR command, the use of run and rise is somewhat different
than with DI. Run is expressed as a percentage of the horizontal
distance between P1 and P2; rise is expressed as a percentage
of the vertical distance between P1 and P2.

        actual run = run parameter ÷ 100 × (P2X – P1X)

        actual rise = rise parameter ÷ 100 × (P2Y – P1Y)
<!-- PDF page 283 -->

     The following illustration shows the effects of using three different sets
     of run/rise parameters. Notice how the text baseline varies as the run
     percentage is greater than, equal to, and less than the value for rise.

     Figure 23-22Effects of Different Rise/Run Parameters

     If the P1/P2 rectangle is square, the DR and DI commands have
     exactly the same effect. The advantage of using the DR command
     is that, as the locations of P1 and P2 change, the slope of the
     baseline changes to match the stretching or compressing of the
     P1/P2 rectangle. For example, if the relative direction is set so that
     rise = run, the slope of the baseline is 45° as long as the P1/P2
     rectangle is square. If the P1/P2 rectangle stretches so that it is twice
     as high as it is wide, the slope of the baseline remains parallel to an
     imaginary line running from P1 to P2 (see illustration below).
<!-- PDF page 284 -->

Figure 23-23Effects of Scaling on Label Direction

Labels begin at the current pen location and thus are drawn parallel to
the directional line, not necessarily on it. Also, negative parameters
have the same effect on direction as described for the DI command.

At least one parameter must not be zero. The ratio of the parameters
to each other is more important than the actual numbers. The table
below lists three common label angles produced by using ones and
zeros.

Table 23-19

DR Command                                    Label Direction

DR 1,0                                        horizontal

DR 0,1                                        vertical
DR 1,1 or DI 0.7,0.7                          diagonal from P1 to P2
(any parameters equal to each other)

The relative size and sign of the two parameters determine the
amount of rotation. If you imagine the current pen location to be the
origin of a coordinate system for the label, you can see that the signs
of the parameters determine in which quadrant the label is in.
<!-- PDF page 285 -->

Figure 23-24Varying Print Direction with DR Command
Parameter Sign

A DR command remains in effect until another DR or DI command is
executed, or until the printer is initialized or set to default conditions.

### Example: Using the DR Command

This example illustrates the use of positive and negative parameters,
how the LB command updates the current pen location, and how DR
updates the Carriage Return point.

Note that this is the same example shown with the DI command. The
only changes are switching the DI to DR and using the 1:0 ratio
instead of the sine and cosine. However, if you print them both and
measure them, you’ll discover that they are slightly different sizes.
The size difference results from the DR command’s use of the
percentage of the P2/P1 distance.

Note   Labels begin at the current pen location and thus are drawn parallel to
the directional line, not necessarily on it.
<!-- PDF page 286 -->

Table 23-20 Example: Using the DR Command
<Esc>E                 Reset the printer.
<Esc>%0B               Enter HP-GL/2 mode.
IN;                    Initialize HP-GL/2 mode.

SP1;                   Select pen number 1 (black).

PA3500,2500;           Specify absolute plotting and move to
                       (3500,2500).

DT#,1;                 Define the “#” character as the label
                       terminator.

DR0,1;LB __1990#;      Set the label direction and print
                       “__1990”.

DR1,1;LB __1991#;      Set the label direction and print
                       “__1991”.

DR1,0;LB__1992#;       Set the label direction and print
                       “__1992”.

DR,1,-1; LB__1993#;    Change the label direction and print
                       “__1993”.

DR,0,-1;LB__1994       Set the label direction, print “__1994”
CR#;                   and Carriage Return.

DR,-1,-1;LB__1995      Set the label direction and print
CR#;                   “__1995”; Carriage Return.
DR,-1,0;LB__1996       Set the label direction and print
CR#;                   “__1996”; Carriage Return.
<Esc>%0A               Enter the PCL mode.
<Esc>E                 Send a reset to end the job and eject
                       the page.
<!-- PDF page 287 -->

     Figure 23-25

     Table 23-21

     Related Commands                Group

     CF, Character Fill Mode         The Character Group

     CP, Character Plot

     DI, Absolute Direction

     DV, Define Variable Text Path

     LB, Label

     SB, Scalable or Bitmap Fonts

     SI, Absolute Character Size

     SL, Character Slant

     SR, Relative Character Size

     IP, Input P1 and P2             The Configuration/Status Group
     IR, Input Relative P1 and P2
<!-- PDF page 288 -->

Table 23-22 POSSIBLE ERROR CONDITIONS:

Error Condition                     Printer Response

both parameters = 0                 ignores command
or
number out of range
