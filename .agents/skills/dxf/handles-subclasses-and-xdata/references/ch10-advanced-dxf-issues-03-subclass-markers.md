# Subclass Markers

> AutoCAD 2012 DXF Reference, Chapter 10 "Advanced DXF Issues"; PDF pages 251-254 (printed pages 243-246).

<!-- PDF page 251 (printed 243) -->

       When filing a stream of group data, a single object may be composed of several
       filer members, one for each level of inheritance where filing is done. Since
       derived classes and levels of inheritance can evolve separately, the data of
       each class filer member must be segregated from other members. This is
       achieved using subclass markers.
       All class filer members are expected to precede their class-specific portion of
       instance data with a “subclass” marker—a 100 group code followed by a string
       with the actual name of the class. This does not affect the state needed to
       define the object's state, but it provides a means for the DXF file parsers to
       direct the group codes to the corresponding application software.
<!-- PDF page 252 (printed 244) -->

           For example, an object that has data from different derived classes would be
           represented as follows:
<!-- PDF page 253 (printed 245) -->

999
FOOGRANDCHILD, defined by class AcDbSonOfSonOfFoo, which
999
 is derived from AcDbSonOfFoo
 0
FOOGRANDCHILD
 5
C2
100
AcDbFoo
999
Uses 10/20/30 group codes
 10
1.1
 20
2.3
 30
7.3
100
AcDbSonOfFoo
999
Also uses 10/20/30 group codes, for a different purpose
 10
1.1
 20
2.3
 30
7.3
100
AcDbSonOfSonOfFoo
999
Also uses 10/20/30 group codes, for yet another purpose
 10
13.2
 20
23.1
 30
31.2
999
Now for the Xdata
1001
APP_1
1070
<!-- PDF page 254 (printed 246) -->

             45
             1001
             APP_2
             1004
             18A5B3EF2C199A
