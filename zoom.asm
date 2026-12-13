; 20x11 scrolling window. LUT entry zero means outside viewport.
zoomon  lda #1
        sta zoom
        lda plane
        sta pia
        ldx #0
        clra
        clrb
header  std ,x++
        cmpx #640
        blo header
        ldx #7680
footer  std ,x++
        cmpx #8000
        blo footer
        inc pia
        lda #$21
        sta $a7dc
        clr $a7db
        ldx #gamepal
shade   lda ,x+
        sta $a7da
        cmpx #gamepal+8
        blo shade
        lda #2
        sta $a7db
        lda params+40
        sta $a7da
        lda params+41
        sta $a7da
        lda #6
        sta $a7db
        lda params+42
        sta $a7da
        lda params+43
        sta $a7da
        ldx #0
        clra
        clrb
wipehud std ,x++
        cmpx #640
        blo wipehud
        jsr hud
        lda #128
        sta left
        sta top
camera  tst zoom
        lbeq camret
        ldd player
        subd #map
        clr py
getrow  cmpd #40
        blo gotrow
        subd #40
        inc py
        bra getrow
gotrow  stb px
        subb left
        cmpb #3
        blo reposition
        cmpb #16
        bhi reposition
        lda py
        suba top
        cmpa #2
        blo reposition
        cmpa #8
        bls camret
reposition lda px
        suba #10
        bcc nonneg
        clra
nonneg  cmpa #20
        bls clampy
        lda #20
clampy  ldb py
        subb #5
        bcc nonnegy
        clrb
nonnegy cmpb #11
        bls compare
        ldb #11
compare cmpd left
        beq camret
        std left
        ldx #vtable
        clra
        clrb
empty   std ,x++
        cmpx #vtable+1760
        blo empty
        lda top
        ldb #40
        mul
        addb left
        adca #0
        ldx #map
        leax d,x
        lslb
        rola
        ldu #vtable
        leau d,u
        ldy #640
bigrow  ldb #20
bigcol  sty ,u++
        jsr render
        leay 2,y
        leax 1,x
        decb
        bne bigcol
        leax 20,x
        leau 40,u
        leay 600,y
        cmpy #7680
        blo bigrow
camret  rts

big     cmpy #0
        lbeq restored
        ldb tile
        ldu #frames
        lda b,u
        beq plain
        cmpb #5
        bne animate
        lda facing
        beq plain
animate ldb flash
        andb #3
        stb phase
        adda phase
        tfr a,b
plain   lda #64
        mul
        ldu #atlas
        leau d,u
        lda plane
        sta pia
        jsr put16
        inc pia
        jsr put16
restored puls d,x,y,u,pc
put16   pshs y
        ldx #16
pair16  ldd ,u++
        std ,y
        leay 40,y
        leax -1,x
        bne pair16
        puls y,pc
frames  fcb 0,0,0,0,33,1,0,0,0,45,37,41,0,0,0,0
        fcb 25,25,25,25,29,29,29,29,0
gamepal fcb $00,0,$14,0,$ff,15,$44,5
zoom    fcb 0
left    fcb 0
top     fcb 0
px      fcb 0
py      fcb 0
phase   fcb 0
facing  fcb 0
atlas   includebin "tiles.bin"

smallmode fcb 0
