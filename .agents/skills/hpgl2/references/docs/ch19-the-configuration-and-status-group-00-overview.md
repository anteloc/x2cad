# The Configuration and Status Group: overview

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group" (opening pages); PDF pages 47-48.

<!-- PDF page 47 -->

19   The Configuration
     and Status Group

     Introduction
     The configuration and status group commands help you:

     -  Establish default conditions and values for HP-GL/2 features.
     -  Scale images in the dimensional units you want to use.
     -  Enlarge/reduce images for different media sizes.
     -  Establish a window (soft-clip limits).
     -  Draw equal-sized and mirror-imaged drawings.
     -  Rotate the HP-GL/2 coordinate system.
     -  Add comments to your HP-GL/2 command sequence.

     Table 19-1 lists the commands described in this chapter.
<!-- PDF page 48 -->

Table 19-1       The Configuration and Status Group Commands

 Command                         Summary

 CO, Comment                     Allows comments to be included in an
                                 HP-GL/2 command sequence.
 DF, Default                     Sets most programmable HP-GL/2
                                 features to their default conditions.

 IN,Initialize                   Sets all programmable HP-GL/2 features
                                 to their default conditions.

 IP, Input P1 and P2             Establishes new or default locations for
                                 the scaling points P1 and P2.

 IR, Input Relative P1           Establishes P1 and P2 locations as a
 and P2                          percentage of the PCL Picture Frame.

 IW, Input Window                Sets up a window (soft-clip limits).

 PG, Advance Full Page           This command is ignored.1

 RO, Rotate Coordinate           Rotates the HP-GL/2 coordinate system.
 System

 RP, Replot                      This command is ignored.

 SC, Scale                       Establishes a user-unit coordinate
                                 system.
 1. These commands, useful in plotter applications, are not the optimal solution for
    PCL 5 printers. Other PCL commands perform similar functions (see the Number
    of Copies and Form Feed command descriptions).
