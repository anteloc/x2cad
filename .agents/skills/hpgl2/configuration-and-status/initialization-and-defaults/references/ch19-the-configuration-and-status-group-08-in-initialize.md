# IN, Initialize

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 67-68.

<!-- PDF page 67 -->

This command resets all programmable HP-GL/2 functions to their
default settings. Use the IN command to return the printer to a known
HP-GL/2 state and to cancel settings that may have been changed by
a previous command sequence. (The <Esc>E Reset issues an automatic
IN command.)

          IN [;]

Notes      In this manual, all command sequence examples begin with IN to
clear unwanted conditions from the previous command sequence,
even though an <Esc>E command automatically executes an IN
command.

Once HP-GL/2 mode is entered and commands are issued, the
HP-GL/2 conditions are no longer initialized. To place HP-GL/2
into the default state, send the IN command.
<!-- PDF page 68 -->

The IN command sets the printer to the same conditions as the DF
command, plus the following:

-  Raises the pen (PU).
-  Returns the pen location to the lower-left corner of the PCL
    Picture Frame (PA0,0).
-  Cancels drawing rotation (RO).
-  Sets P1 and P2 to the lower-left and upper-right corners,
    respectively, of the PCL Picture Frame (IP).
-  Sets pen width mode to metric; units are millimeters (WU).
-  Sets the pen width to 0.35 mm (PW).
-  Sets number of pens to 2 (black [1] and white [0]).

Table 19-9

 Affected Commands                   Group

 DF, RO, IP                          Configuration/Status Group

 PD, PU,                             Vector Group

 WU, PW                              Line and Fill Attributes Group

Table 19-10

 Related Commands                    Group

 DF, Default Values                  Configuration/Status Group
