<!-- Generated contents. Numbers are lines in this file. -->
  - 21: Common Dimension Group Codes
  - 126: Aligned Dimension Group Codes
  - 164: Linear and Rotated Dimension Group Codes
  - 206: Radial and Diameter Dimension Group Codes
  - 239: Angular Dimension Group Codes
  - 287: Ordinate Dimension Group Codes
  - 316: Dimension Style Overrides
  - 340: Definition points by dimension type (transcribed from the figures on PDF pages 89 and 91-94)
<!-- Source starts below. -->

# DIMENSION

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 86-94 (printed pages 78-86).

<!-- PDF page 86 (printed 78) -->

             Dimension entity definitions consist of group codes that are common to all
             dimension types, followed by codes specific to the type.

### Common Dimension Group Codes

             The following group codes apply to all dimension entity types. In addition to
             the group codes described here, see Common Group Codes for Entities on
             page 61. For information about abbreviations and formatting used in this
             table, see Formatting Conventions in This Reference on page 2.

Common dimension group codes
Group code         Description

100                Subclass marker (AcDbDimension)

280                Version number:
                   0 = 2010

2                  Name of the block that contains the entities that make up the dimension picture

10                 Definition point (in WCS)
                   DXF: X value; APP: 3D point

20, 30             DXF: Y and Z values of definition point (in WCS)

11                 Middle point of dimension text (in OCS)
                   DXF: X value; APP: 3D point

21, 31             DXF: Y and Z values of middle point of dimension text (in OCS)

70                 Dimension type:
                   Values 0-6 are integer values that represent the dimension type. Values 32, 64, and 128
                   are bit values, which are added to the integer values (value 32 is always set in R13 and
                   later releases)
<!-- PDF page 87 (printed 79) -->

Common dimension group codes
Group code      Description
                0 = Rotated, horizontal, or vertical; 1 = Aligned
                2 = Angular; 3 = Diameter; 4 = Radius
                5 = Angular 3 point; 6 = Ordinate
                32 = Indicates that the block reference (group code 2) is referenced by this dimension
                only
                64 = Ordinate type. This is a bit value (bit 7) used only with integer value 6. If set, ordinate
                is X-type; if not set, ordinate is Y-type
                128 = This is a bit value (bit 8) added to the other group 70 values if the dimension text
                has been positioned at a user-defined location rather than at the default location

71              Attachment point:
                1 = Top left; 2 = Top center; 3 = Top right
                4 = Middle left; 5 = Middle center; 6 = Middle right
                7 = Bottom left; 8 = Bottom center; 9 = Bottom right

72              Dimension text line-spacing style (optional):
                1 (or missing) = At least (taller characters will override)
                2 = Exact (taller characters will not override)

41              Dimension text-line spacing factor (optional):
                Percentage of default (3-on-5) line spacing to be applied. Valid values range from 0.25
                to 4.00

42              Actual measurement (optional; read-only value)

1               Dimension text explicitly entered by the user. Optional; default is the measurement. If
                null or “<>”, the dimension measurement is drawn as the text, if ““ (one blank space),
                the text is suppressed. Anything else is drawn as the text

53              The optional group code 53 is the rotation angle of the dimension text away from its default
                orientation (the direction of the dimension line) (optional)

51              All dimension types have an optional 51 group code, which indicates the horizontal direc-
                tion for the dimension entity. The dimension entity determines the orientation of dimension
                text and lines for horizontal, vertical, and rotated linear dimensions
                This group value is the negative of the angle between the OCS X axis and the UCS X axis.
                It is always in the XY plane of the OCS

210             Extrusion direction (optional; default = 0, 0, 1)
                DXF: X value; APP: 3D vector
<!-- PDF page 88 (printed 80) -->

Common dimension group codes
Group code            Description

220, 230              DXF: Y and Z values of extrusion direction (optional)

3                     Dimension style name

             Xdata belonging to the application ID "ACAD" follows a dimension entity if
             any dimension overrides have been applied to this entity. See Dimension Style
             Overrides on page 86.
             For all dimension types, the following group codes represent 3D WCS points:

             -    (10, 20, 30)

             -    (13, 23, 33)

             -    (14, 24, 34)

             -    (15, 25, 35)

             For all dimension types, the following group codes represent 3D OCS points:

             -    (11, 21, 31)

             -    (12, 22, 32)

             -    (16, 26, 36)

### Aligned Dimension Group Codes

             The following group codes apply to aligned dimensions. In addition to the
             group codes described here, those listed in Common Group Codes for Entities
             on page 61 and Common Dimension Group Codes on page 78 can also be
             present. For information about abbreviations and formatting used in this table,
             see Formatting Conventions in This Reference on page 2.

Aligned dimension group codes
Group code       Description

100              Subclass marker (AcDbAlignedDimension)

12               Insertion point for clones of a dimension—Baseline and Continue (in OCS)
                 DXF: X value; APP: 3D point
<!-- PDF page 89 (printed 81) -->

Aligned dimension group codes
Group code     Description

22, 32         DXF: Y and Z values of insertion point for clones of a dimension—Baseline and Continue (in
               OCS)

13             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

23, 33         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

14             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

24, 34         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

             The point (13,23,33) specifies the start point of the first extension line and
             the point (14,24,34) specifies the start point of the second extension line.
             Point (10,20,30) specifies the dimension line location. The point (11,21,31)
             specifies the midpoint of the dimension text.

### Linear and Rotated Dimension Group Codes

             The following group codes apply to linear and rotated dimensions (note that
             linear and rotated dimensions are part of the AcDbAlignedDimension subclass).
             In addition to the group codes described here, those listed in Common Group
             Codes for Entities on page 61 and Common Dimension Group Codes on page
             78 can also be present. For information about abbreviations and formatting
             used in this table, see Formatting Conventions in This Reference on page 2.

Linear and rotated dimension group codes
Group code     Description

100            Subclass marker (AcDbAlignedDimension)

12             Insertion point for clones of a dimension—Baseline and Continue (in OCS)
<!-- PDF page 90 (printed 82) -->

Linear and rotated dimension group codes
Group code    Description
              DXF: X value; APP: 3D point

22, 32        DXF: Y and Z values of insertion point for clones of a dimension—Baseline and Continue (in
              OCS)

13            Definition point for linear and angular dimensions (in WCS)
              DXF: X value; APP: 3D point

23, 33        DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

14            Definition point for linear and angular dimensions (in WCS)
              DXF: X value; APP: 3D point

24, 34        DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

50            Angle of rotated, horizontal, or vertical dimensions

52            Linear dimension types with an oblique angle have an optional group code 52. When added
              to the rotation angle of the linear dimension (group code 50), it gives the angle of the extension
              lines

100           Subclass marker (AcDbRotatedDimension)

### Radial and Diameter Dimension Group Codes

             The following group codes apply to radial and diameter dimensions. In
             addition to the group codes described here, those listed in Common Group
             Codes for Entities on page 61 and Common Dimension Group Codes on page
             78 can also be present. For information about abbreviations and formatting
             used in this table, see Formatting Conventions in This Reference on page 2.

Radial and diameter dimension group codes
Group code         Description

100                Subclass marker (AcDbRadialDimension or AcDbDiametricDimension)

15                 Definition point for diameter, radius, and angular dimensions (in WCS)
                   DXF: X value; APP: 3D point
<!-- PDF page 91 (printed 83) -->

Radial and diameter dimension group codes
Group code         Description

25, 35             DXF: Y and Z values of definition point for diameter, radius, and angular dimensions (in
                   WCS)

40                 Leader length for radius and diameter dimensions

             The point (15,25,35) specifies the first point of the dimension line on the
             circle/arc and the point (10,20,30) specifies the point opposite the first point.
             The point (11,21,31) specifies the midpoint of the dimension text.

             The point (15,25,35) specifies the first point of the dimension line on the
             circle/arc and the point (10,20,30) specifies the center of the circle/arc. The
             point (11,21,31) specifies the midpoint of the dimension text.

### Angular Dimension Group Codes

             The following group codes apply to angular dimensions. In addition to the
             group codes described here, those listed in Common Group Codes for Entities
             on page 61 and Common Dimension Group Codes on page 78 can also be
<!-- PDF page 92 (printed 84) -->

             present. For information about abbreviations and formatting used in this table,
             see Formatting Conventions in This Reference on page 2.

Angular dimension group codes
Group code     Description

100            Subclass marker (AcDb3PointAngularDimension)

13             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

23, 33         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

14             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

24, 34         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

15             Definition point for diameter, radius, and angular dimensions (in WCS) DXF: X value; APP: 3D
               point

25, 35         DXF: Y and Z values of definition point for diameter, radius, and angular dimensions (in WCS)

16             Point defining dimension arc for angular dimensions (in OCS)
               DXF: X value; APP: 3D point

26, 36         DXF: Y and Z values of point defining dimension arc for angular dimensions (in OCS)

             The points (13,23,33) and (14,24,34) specify the endpoints of the line used
             to determine the first extension line. Points (10,20,30) and (15,25,35) specify
             the endpoints of the line used to determine the second extension line. Point
             (16,26,36) specifies the location of the dimension line arc. The point (11,21,31)
             specifies the midpoint of the dimension text.

             The point (15,25,35) specifies the vertex of the angle. The points (13,23,33)
             and (14,24,34) specify the endpoints of the extension lines. The point
<!-- PDF page 93 (printed 85) -->

             (10,20,30) specifies the location of the dimension line arc and the point
             (11,21,31) specifies the midpoint of the dimension text.

### Ordinate Dimension Group Codes

             The following group codes apply to ordinate dimensions. In addition to the
             group codes described here, those listed in Common Group Codes for Entities
             on page 61 and Common Dimension Group Codes on page 78 can also be
             present. For information about abbreviations and formatting used in this table,
             see Formatting Conventions in This Reference on page 2.

Ordinate dimension group codes
Group code     Description

100            Subclass marker (AcDbOrdinateDimension)

13             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

23, 33         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

14             Definition point for linear and angular dimensions (in WCS)
               DXF: X value; APP: 3D point

24, 34         DXF: Y and Z values of definition point for linear and angular dimensions (in WCS)

             The point (13,23,33) specifies the feature location and the point (14,24,34)
             specifies the leader endpoint. The point (11,21,31) specifies the midpoint of
             the dimension text. Point (10,20,30) is placed at the origin of the UCS that is
             current when the dimension is created.
<!-- PDF page 94 (printed 86) -->

### Dimension Style Overrides

           Dimension style overrides can be applied to dimension, leader, and tolerance
           entities. Any overrides applied to these entities are stored in the entity as
           xdata. The overridden dimension variable group codes and the related values
           are contained within group 1002 control strings. The following example shows
           the xdata of a dimension entity where the DIMTOL and DIMCLRE variables
           have been overridden.
             (setq diment (car (entsel)))           ; Select dimension entity
             (setq elst (entget diment '("ACAD"))) ; Get entity definition list
             (assoc -3 elst)                        ; Extract xdata only

           This code returns the following:
             (-3 ("ACAD"                      Start of the ACAD APPID section
             of xdata
              (1000 . "DSTYLE") (1002 . "{") Beginning of the dimstyle subsec
             tion
              (1070 . 177) (1070 . 3)        The DIMCLRE (code 177) override +
              value (3)
              (1070 . 71) (1070 . 1)         The DIMTOL (code 71) override +
             value (1)
              (1002 . "}") ))                End dimstyle subsection and ACAD
             section

### Definition points by dimension type (transcribed from the figures on PDF pages 89 and 91-94)

> Transcription added by this conversion: what the figures show (the point groups drawn on each sample dimension).
> The paragraphs above each figure say the same in words.

| Type (group 70, low bits) | Definition points shown in the figure |
|---|---|
| Linear / rotated / aligned (0, 1) | 10 definition point (dimension line location); 11 text midpoint; 13 first extension line origin; 14 second extension line origin |
| Diameter (3) | 10 and 15 are the two points on the circle (opposite each other); 11 text midpoint |
| Radius (4) | 10 center of the circle or arc; 15 point on the circle or arc; 11 text midpoint |
| Angular, two lines (2) | 13 and 14 are the endpoints of the first line; 15 and 10 are the endpoints of the second line; 16 location of the dimension arc; 11 text midpoint |
| Angular, three points (5) | 15 vertex; 13 and 14 the endpoints of the angle's two sides (extension lines); 10 location of the dimension arc; 11 text midpoint |
| Ordinate (6) | 10 origin of the UCS current when the dimension was created; 13 feature location; 14 leader endpoint; 11 text midpoint |
