# IR, Input Relative P1 and P2

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 72-75.

<!-- PDF page 72 -->

This command establishes new or default locations for the scaling
points P1 and P2 relative to the PCL Picture Frame size. P1 and P2
are used by the Scale (SC) command to establish user-unit scaling.
IR can also be used in advanced techniques such as printing
mirror-images, enlarging/reducing drawings, and enlarging/reducing
relative character size, or changing label (text) direction.

        IR XP1,YP1,[XP2,YP2;] or

        IR [;]

                                      Functional
 Parameter          Format            Range          Default

 XP1YP1[XP2YP2;]    clamped real      0 to 100%       0,0,100,100%

When P1 and P2 are set using IR, the scaled area is page size-
independent. As the PCL Picture Frame changes size, P1 and P2
keep the same relative position within the PCL Picture Frame
boundaries.

-  No Parameters — Defaults P1 and P2 to the lower-left and
    upper-right corners of the PCL Picture Frame, respectively.
-  X,Y Coordinates — Specify the location of P1 (and, optionally,
    P2) as percentages of the PCL Picture Frame limits (specifying
    P2 is not required). If P2 is not specified, P2 tracks P1; the P2
    coordinates change so that the distances of X and Y between
    P1 and P2 remain the same. This tracking process can cause
    P2 to locate outside the effective window. Used carefully, the
    tracking function can be useful for preparing more than one
    equal-sized drawing on a page. For an example, refer to
    “Drawing Equal-Sized Pictures on a Page” earlier in this chapter.
-  Neither X,Y coordinate of P1 can equal the corresponding
    coordinate of P2. If either coordinate of P1 equals the
    corresponding coordinate of P2, the coordinate of P2 is
    incremented by 1 plotter unit.
<!-- PDF page 73 -->

     Sending the command IR25,25,75,75 establishes new locations for
     P1 and P2 that create an area half as high and half as wide as the
     PCL Picture Frame, in the center of the picture frame. Refer to the
     following illustration.

     Figure 19-10Example: P1 and P2 command

     P1 or P2 can also be set outside the PCL Picture Frame by specifying
     parameters less than zero and greater than 100. For example,
     sending (IR-50,0,200,100) would set P1 and P2 as shown in the
     following illustration.

     Figure 19-11Example: P1 and P2 command
<!-- PDF page 74 -->

If you specify P1 and P2 beyond the PCL Picture Frame, your drawing
is scaled with respect to those locations; however, only the portion of
the drawing fitting within the effective window is drawn.

Note          The specified P1/P2 percentages are converted to the equivalent
plotter unit coordinates. If the coordinate system orientation
subsequently changes (for example, by sending an RO command),
the plotter unit position is maintained with respect to the new
orientation. If an IP command without parameters is executed after
the axes have been rotated with the RO command, P1 and P2
locations change to reflect the rotation.

The locations of P1 and P2 interact with the following commands:

Table 19-13 Commands Affected by P1/P2

 Command                           Group

 IW, Input Window                  The Configuration/Status Group

 RO, Rotate Coordinate System
 SC, Scale

 FT, Fill Type                     The Line and Fill Attributes Group

 LT, Line Type

 PW, Pen Width

 WU, Pen Width Unit Selection

 DR, Relative Direction            The Character Group

 LB, Label

 SR, Relative Character Size

An IR command remains in effect until another IR command is
executed, an IP command is executed, or the printer is initialized.
<!-- PDF page 75 -->

Table 19-14

 Related Commands                     Group

 IP, Input P1 and P2                  The Configuration/Status Group
