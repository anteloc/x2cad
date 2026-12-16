# XRECORD

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 220-222 (printed pages 212-214).

<!-- PDF page 220 (printed 212) -->

                The following group codes are common to all xrecord objects. In addition to
                the group codes described here, see Common Group Codes for Objects on
                page 160. For information about abbreviations and formatting used in this
                table, see Formatting Conventions in This Reference on page 2.

Xrecord group codes
Group code        Description

100               Subclass marker (AcDbXrecord)

280               Duplicate record cloning flag (determines how to merge duplicate entries):
                  0 = Not applicable
                  1 = Keep existing
                  2 = Use clone
                  3 = <xref>$0$<name>
                  4 = $0$<name>
                  5 = Unmangle name

1-369 (except     These values can be used by an application in any way
5 and 105)

                Xrecord objects are used to store and manage arbitrary data. They are composed
                of DXF group codes with “normal object” groups (that is, non-xdata group
                codes), ranging from 1 through 369 for supported ranges. This object is similar
                in concept to xdata but is not limited by size or order.
<!-- PDF page 221 (printed 213) -->

Xrecord objects are designed to work in such a way as to not offend releases
                                                                           ®
R13c0 through R13c3. However, if read into a pre-R13c4 version of AutoCAD ,
xrecord objects disappear.
<!-- PDF page 222 (printed 214) -->

214
