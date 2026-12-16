# FIELD

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 176-178 (printed pages 168-170).

<!-- PDF page 176 (printed 168) -->

           The following group codes are used by FIELD objects. In addition to the group
           codes described here, see Common Group Codes for Objects on page 160. For
<!-- PDF page 177 (printed 169) -->

information about abbreviations and formatting used in this table, see
Formatting Conventions in This Reference on page 2.

FIELD group codes
Group code     Description

0              Object name (ACAD_FIELD)

1              Evaluator ID

2              Field code string

3              Overflow of field code string

90             Number of child fields

360            Child field ID (AcDbHardOwnershipId); repeats for number of children

97             Number of object IDs used in the field code

331            Object ID used in the field code (AcDbSoftPointerId); repeats for the
               number of object IDs used in the field code

93             Number of the data set in the field

6              Key string for the field data; a key-field pair is repeated for the number
               of data sets in the field

7              Key string for the evaluated cache; this key is hard-coded as
               ACFD_FIELD_VALUE

90             Data type of field value

91             Long value (if data type of field value is long)

140            Double value (if data type of field value is double)

330            ID value, AcDbSoftPointerId (if data type of field value is ID)

92             Binary data buffer size (if data type of field value is binary)

310            Binary data (if data type of field value is binary)
<!-- PDF page 178 (printed 170) -->

             FIELD group codes
             Group code           Description

             301                  Format string

             9                    Overflow of format string

             98                   Length of format string
