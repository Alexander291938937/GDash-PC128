 ; GDash PC128. Screen 320x200, MO attributes. 40x22 tiles.
pia     equ $a7c0
keys    equ $a7c1
vsync   equ $a7e7
map     equ $3000
vtable  equ $3400
params  equ $3b00
goal    equ params
clock   equ params+1
value   equ params+2
extra   equ params+3
magic   equ params+4
slow    equ params+5
inter   equ params+6
perm    equ params+7
lut     equ params+24
        org $4000
entry   orcc #$50
        lds #$3ff0
        lda pia
        anda #$30
        sta plane
        clra
        sta $a7dc
        sta $a7dd
        sta $a7db
        lda #$21
        sta $a7dc
        ldx #bootpal
bootc   lda ,x+
        sta $a7da
        cmpx #bootpal+8
        blo bootc
        lda plane
        sta pia
        ldx #splash
        jsr decode
        inc pia
        jsr decode
        jsr release
        jsr theme
start   jsr space
        bmi start
        jsr release
        jsr compact
        jmp introinit
compact clr zoom
        clra
        sta $a7dc
        sta $a7db
        ldx #palette
pal     lda ,x+
        sta $a7da
        cmpx #palette+32
        blo pal
        ldx #vtable
        ldy #640
row     ldb #40
addr    sty ,x++
        leay 1,y
        decb
        bne addr
        leay 280,y
        cmpx #vtable+1760
        blo row
        rts
introinit lda #2
        ldx #map-128
bounds  sta ,x+
        cmpx #map+1008
        blo bounds
        lda #177
        sta rng
        clr stage
        lda #4
        sta $a7ce
        sta $a7cf
newgame lda #3
        sta lives
        clra
        clrb
        std points
        clr high
load    lds #$3ff0
        jsr compact
        jsr clear
        ldx #records
        ldb stage
        beq copy
seek    leax 484,x
        decb
        bne seek
copy    ldy #params
        ldb #44
head    lda ,x+
        sta ,y+
        decb
        bne head
        ldu #lut
        ldy #map
unpack  ldb ,x
        lsrb
        lsrb
        lsrb
        lsrb
        lda b,u
        sta ,y+
        ldb ,x+
        andb #15
        lda b,u
        sta ,y+
        cmpy #map+880
        blo unpack
        clr facing
        clr smallmode
        clr gems
        clr tick
        clr power
        clr change
        clr bio
        clr elapsed
        clr flash
        clr sound
        ldx #map
paint   lda ,x
        cmpa #5
        bne paint2
        stx player
paint2  nop
        leax 1,x
        cmpx #map+880
        blo paint
        jsr zoomon
pause   ldx #ready
        jsr status
        ldx #params+8
        ldy #7680
        ldb #16
name    pshs b
        ldb ,x+
        jsr glyph
        puls b
        decb
        bne name
        jsr release
wait    jsr space
        bpl play
        lda #$60
        sta keys
        tst keys
        bpl toggle
        lda #$32
        sta keys
        tst keys
        bpl forward
        lda #$52
        sta keys
        tst keys
        bmi wait
        dec stage
        bpl selected
        lda total
        deca
        sta stage
        bra selected
toggle  lda #$60
        sta keys
        tst keys
        bpl toggle
        tst zoom
        bne overview
        jsr zoomon
        lbra pause
overview inc smallmode
        jsr compact
        jsr clear
        ldx #map
mini    jsr render
        leax 1,x
        cmpx #map+880
        blo mini
        ldx #labels
        ldy #160
        jsr text
        jsr hud
        lbra pause
forward inc stage
        lda stage
        cmpa total
        blo selected
        clr stage
selected jsr release
        lbra newgame
play    jsr release
        tst zoom
        bne resume
        tst smallmode
        bne resume
        jsr zoomon
resume  ldx #7680
        clra
        clrb
nostrip std ,x++
        cmpx #8000
        blo nostrip
        clr elapsed
        clr oldsync
loop    lda #$38
        sta keys
        tst keys
        lbpl pause
        lda #$2a
        sta keys
        tst keys
        lbpl load
        inc flash
        ldx player
        jsr render
        jsr move
        jsr camera
        clr bio
        clr free
        ldx #map
scan    jsr timing
        lda ,x
        bmi skip
        anda #31
        cmpa #3
        blo next
        cmpa #4
        bls fall
        cmpa #10
        beq blob
        cmpa #12
        beq grow
        cmpa #15
        beq grow
        cmpa #24
        beq grow
        cmpa #16
        blo next
        jsr enemy
        bra next
skip    anda #$7f
        sta ,x
        bra next
fall    jsr gravity
        bra next
blob    jsr amoeba
        bra next
grow    jsr expand
next    leax 1,x
        cmpx #map+880
        blo scan
        tst change
        bne finish
        tst bio
        beq finish
        lda #4
        tst free
        beq convert
        lda bio
        cmpa #200
        blo finish
        lda #3
convert sta change
finish  jsr audio
delay   jsr timing
        lda elapsed
        cmpa speed
        blo delay
        clr elapsed
        lbra loop
; Poll every cell including long physics sweeps.
timing  lda vsync
        anda #$80
        cmpa oldsync
        beq endtim
        sta oldsync
        tsta
        beq endtim
        inc elapsed
        inc tick
        lda tick
        cmpa #50
        blo endtim
        clr tick
        dec clock
        lbeq dead
        tst slow
        beq timed
        dec slow
timed   tst power
        beq endsec
        tst magic
        beq endsec
        dec magic
endsec  jsr hud
endtim  rts

space   lda #$40
        sta keys
        tst keys
        bpl held
        lda $a7cd
        beq absent
        bita #$40
        beq fire
absent  lda #$80
held    rts
fire    clra
        rts
release jsr space
        bpl release
        lda #$32
        sta keys
        tst keys
        bpl release
        lda #$52
        sta keys
        tst keys
        bpl release
        rts
move    clr facing
        jsr space
        bpl grab
        clr snap
        bra check
grab    inc snap
check   ldu #controls
poll    lda ,u++
        sta keys
        tst keys
        bpl found
        cmpu #controls+8
        blo poll
        lda $a7cc
        anda #15
        beq nojoy
        cmpa #15
        beq nojoy
        ldb #-40
        bita #1
        beq chose
        ldb #40
        bita #2
        beq chose
        ldb #-1
        bita #4
        beq chose
        ldb #1
        bra chose
nojoy   rts
found   ldb -1,u
chose   nop
        lda #53
        tstb
        bpl east
        lda #49
east    sta facing
        ldx player
        leax b,x
        lda ,x
        anda #31
        cmpa #7
        lbeq success
        cmpa #3
        bne collect
        cmpb #1
        beq push
        cmpb #-1
        bne blocked
push    tst b,x
        bne blocked
        pshs x
        leax b,x
        sta ,x
        jsr render
        puls x
        bra walk
collect cmpa #4
        bne soil
        ldb value
        lda gems
        cmpa goal
        blo normal
        ldb extra
normal  clra
        jsr addpts
        inc gems
        bne added
        dec gems
added   nop
        lda #12
        sta sound
        jsr hud
        lda gems
        cmpa goal
        bne walk
        jsr unlock
        bra walk
soil    cmpa #1
        bhi blocked
        sta sound
walk    clr ,x
        tst snap
        bne redraw
        ldu player
        clr ,u
        stx player
        exg x,u
        jsr render
        ldx player
        lda #5
        sta ,x
redraw  jmp render
blocked rts
unlock  pshs x
        lda #13
        sta sound
        ldx #map
find    lda ,x
        cmpa #6
        beq open
        cmpa #14
        bne more
open    lda #7
        sta ,x
        jsr render
more    leax 1,x
        cmpx #map+880
        blo find
        puls x,pc
addpts  addd points
        std points
        bcc small
        inc high
small   rts

dead    lds #$3ff0
        ldx #lost
        jsr playfx
        tst inter
        lbne advance
        dec lives
        lbne load
        ldx #over
        bra message
success lds #$3ff0
        ldx #wonfx
        jsr playfx
        lda clock
        ldb difficulty
        mul
        jsr addpts
        tst inter
        beq advance
        lda lives
        cmpa #9
        bhs advance
        inc lives
advance inc stage
        lda stage
        cmpa total
        lblo load
        jsr hud
        ldx #won
message jsr status
        jsr release
again   jsr space
        bmi again
        clr stage
        lbra newgame

; X = current cell, bit 6 falling, bit 7 already processed
gravity lda 40,x
        lbeq down
        anda #31
        cmpa #11
        beq slime
        ldb ,x
        bitb #64
        beq resting
        cmpa #5
        lbeq dead
        cmpa #13
        lbeq dead
        cmpa #16
        blo testwall
        leax 40,x
        jsr explode
        leax -40,x
        rts
testwall cmpa #9
        beq trans
resting ldb ,x
        bpl settled
        tst sound
        bne settled
        ldb #2
        stb sound
        ldb ,x
settled nop
        andb #31
        stb ,x
        cmpa #3
        beq rounded
        cmpa #4
        beq rounded
        cmpa #8
        bne solid
rounded tst -1,x
        bne right
        tst 39,x
        bne right
        lda ,x
        ora #64
        leay -1,x
        bra transfer
right   tst 1,x
        bne solid
        tst 41,x
        bne solid
        leay 1,x
        bra falling
solid   rts
slime   jsr rand
        bita perm
        bne solid
        tst 80,x
        bne solid
        leay 80,x
        bra falling
trans   lda #1
        sta power
        tst magic
        beq vanish
        tst 80,x
        bne vanish
        lda ,x
        eora #7
        ora #$c0
        leay 80,x
        bra transfer
down    leay 40,x
falling lda ,x
        ora #$c0
transfer sta ,y
        exg x,y
        jsr render
        exg x,y
vanish  clr ,x
        jmp render
rand    lda rng
        lsra
        bcc store
        eora #$b8
store   sta rng
        rts
expand  lda ,x
        cmpa #12
        beq hor
        tst -40,x
        bne below
        sta -40,x
        leax -40,x
        jsr render
        leax 40,x
below   tst 40,x
        bne donev
        ora #128
        sta 40,x
        leax 40,x
        jsr render
        leax -40,x
donev   lda ,x
        cmpa #15
        beq exdone
hor     nop
        tst -1,x
        bne exright
        sta -1,x
        leax -1,x
        jsr render
        leax 1,x
exright tst 1,x
        bne exdone
        ora #128
        sta 1,x
        leax 1,x
        jsr render
        leax -1,x
exdone  rts
amoeba  lda change
        beq living
        sta ,x
        jmp render
living  lda bio
        cmpa #250
        bhs count
        inc bio
count   ldu #offsets
area    ldb ,u+
        lda b,x
        cmpa #1
        bls room
        cmpu #offsets+4
        blo area
        rts
room    lda #1
        sta free
        jsr rand
        tst slow
        beq fast
        cmpa #8
        bhi exdone
fast    cmpa #70
        bhi exdone
        jsr rand
        anda #3
        ldu #offsets
        ldb a,u
        lda b,x
        cmpa #1
        bhi exdone
        lda #10
        tstb
        bmi seed
        ora #128
seed    pshs x
        leax b,x
        sta ,x
        jsr render
        puls x,pc

enemy   ldu #offsets
near    ldb ,u+
        lda b,x
        anda #31
        cmpa #5
        lbeq dead
        cmpa #13
        lbeq dead
        cmpa #10
        lbeq explode
        cmpu #offsets+4
        blo near
        ldu #offsets
        lda #1
        ldb ,x
        bitb #4
        bne clockwise
        nega
clockwise sta turn
        adda ,x
        anda #3
        ldb a,u
        tst b,x
        beq fly
        lda ,x
        anda #3
        ldb a,u
        tst b,x
        beq fly
        suba turn
        anda #3
        sta dir
        lda ,x
        anda #$1c
        ora dir
        sta ,x
        jmp render
fly     sta dir
        lda ,x
        anda #$1c
        ora dir
        tstb
        bmi back
        ora #128
back    leay b,x
        lbra transfer
explode lda ,x
        anda #4
        sta debris
        pshs x
        ldu #blast
blast1  ldb ,u+
        ldx ,s
        leax b,x
        lda ,x
        cmpa #2
        beq blast2
        cmpa #6
        beq blast2
        cmpa #7
        beq blast2
        cmpa #5
        lbeq dead
        lda debris
        sta ,x
        jsr render
blast2  cmpu #blast+9
        blo blast1
        lda #6
        sta sound
        puls x,pc
        include "sound.asm"
; Unpack one 8000-byte plane from the cassette payload
decode  ldy #0
packet  ldb ,x+
        beq unpacked
        bmi match
literal lda ,x+
        sta ,y+
        decb
        bne literal
        bra packet
match   andb #127
        addb #3
        ldu ,x++
repeat  lda ,u+
        sta ,y+
        decb
        bne repeat
        bra packet
unpacked rts
bootpal fcb $00,$00,$11,$04,$22,$08,$ff,$0f
clear   lda plane
        sta pia
        ldx #0
        ldd #$7070
wipe    std ,x++
        cmpx #8000
        blo wipe
        inc pia
        ldx #0
        clra
        clrb
wipe2   std ,x++
        cmpx #8000
        blo wipe2
        rts
render  pshs d,x,y,u
        lda ,x
        anda #31
        sta tile
        tfr x,d
        subd #map
        lslb
        rola
        ldy #vtable
        ldy d,y
        tst zoom
        lbne big
        ldx #colors
        ldb tile
        lda plane
        sta pia
        lda b,x
        sta ,y
        sta 40,y
        sta 80,y
        sta 120,y
        sta 160,y
        sta 200,y
        sta 240,y
        sta 280,y
        inc pia
        ldu #anim
        cmpb #24
        beq fixed
        cmpb #16
        bhs insect
        leau 128,u
        cmpb #4
        beq animated
        leau 64,u
        cmpb #10
        beq animated
        leau 64,u
        cmpb #11
        beq animated
        leau 64,u
        cmpb #9
        beq animated
fixed   ldu #sprites
        lda flash
        bita #1
        beq still
        cmpb #5
        bne still
        ldu #alternate-40
        bra still
insect  cmpb #20
        blo animated
        leau 64,u
animated ldb flash
        andb #7
still   lda #8
        mul
        leau d,u
        bsr blit
        puls d,x,y,u,pc
blit    lda ,u+
        sta ,y
        lda ,u+
        sta 40,y
        lda ,u+
        sta 80,y
        lda ,u+
        sta 120,y
        lda ,u+
        sta 160,y
        lda ,u+
        sta 200,y
        lda ,u+
        sta 240,y
        lda ,u+
        sta 280,y
        leay 1,y
        rts
status  ldy #7680
text    ldb ,x+
        beq ret
        bsr glyph
        bra text
ret     rts
glyph   tst zoom
        beq normalfont
        cmpy #640
        lblo wide
normalfont subb #32
        lda #8
        mul
        ldu #font
        leau d,u
        bra blit

hud     pshs d,x,y,u
        tst zoom
        lbne classic
        ldy #161
        ldb stage
        incb
        jsr pair
        ldy #165
        ldb gems
        jsr triple
        ldy #169
        ldb goal
        jsr triple
        ldy #174
        ldb clock
        jsr triple
        ldy #179
        ldb lives
        addb #48
        jsr glyph
        ldy #190
        ldb difficulty
        addb #48
        jsr glyph
        ldy #182
score   lda high
        sta temp
        ldd points
        ldx #divs
digits  clr digit
divide  tst temp
        bne subtract
        cmpd ,x
        blo emit
subtract subd ,x
        bcc nocarry
        dec temp
nocarry inc digit
        bra divide
emit    pshs d
        ldb digit
        cmpx #divs
        bne output
        clra
        bsr pair
        bra written
output  addb #48
        jsr glyph
written puls d
        leax 2,x
        cmpx #divs+10
        blo digits
        puls d,x,y,u,pc
triple  lda #48
hundred cmpb #100
        blo lower
        subb #100
        inca
        bra hundred
lower   pshs b
        tfr a,b
        jsr glyph
        puls b
pair    lda #48
tens    cmpb #10
        blo units
        subb #10
        inca
        bra tens
units   pshs b
        tfr a,b
        jsr glyph
        puls b
        addb #48
        jmp glyph
divs    fdb 10000,1000,100,10,1
controls fcb $62,-40,$42,40,$32,1,$52,-1
offsets fcb -40,1,40,-1
blast   fcb -41,-40,-39,-1,0,1,39,40,41
labels  fcc "C00 G000 000 T000 V0 P000000 D0   GDASH"
        fcb 0
ready   fcc "                 SX DX Z VISTA   SPAZIO "
        fcb 0
won     fcc " RACCOLTA COMPLETATA     SPAZIO RIGIOCA "
        fcb 0
over    fcc " FINE PARTITA            SPAZIO RIGIOCA "
        fcb 0
palette fcb $00,0,$13,0,$f2,2,$af,0,$21,5,$44,5,$f0,15,$ff,15
        fcb $25,1,$68,5,$f3,4,$43,8,$34,5,$53,7,$f3,15,$97,12
colors  fcb $00,$18,$b4,$f0,$e4,$30,$b4,$a0,$90,$d4,$20,$a4,$93,$50,$00,$90
        fcb $f0,$f0,$f0,$f0,$d0,$d0,$d0,$d0,$90
sprites fdb 0,0,0,0
        fcb $ef,$ba,$ff,$dd,$77,$fe,$db,$ff
        fcb $ff,$81,$bd,$a5,$a5,$bd,$81,$ff
        fcb $3c,$7e,$cf,$bf,$ff,$fe,$7c,$38
        fcb $18,$3c,$7e,$ff,$66,$3c,$18,0
        fcb $24,$7e,$7e,$3c,$5a,$18,$3c,$66
        fcb $ff,$81,$a5,$99,$99,$a5,$81,$ff
        fcb $ff,$81,$bd,$a5,$ad,$a5,$bd,$ff
        fcb $fe,$fe,$fe,0,$ef,$ef,$ef,0
        fcb $aa,$55,$aa,$55,$aa,$55,$aa,$55
        fcb $3b,$7d,$d7,$ff,$db,$7e,$f7,$ac
        fcb $00,$33,$cc,$ff,$77,$dd,$44,0
        fcb $ff,$81,$a5,$e7,$a5,$81,$ff,0
        fcb $7e,$db,$ff,$99,$7e,$24,$24,0
        fdb 0,0,0,0,$7777,$dddd,$7777,$dddd
        fcb $18,$5a,$3c,$e7,$e7,$3c,$5a,$18
        fcb $18,$5a,$3c,$e7,$e7,$3c,$5a,$18
        fcb $18,$5a,$3c,$e7,$e7,$3c,$5a,$18
        fcb $18,$5a,$3c,$e7,$e7,$3c,$5a,$18
        fcb $42,$a5,$ff,$7e,$3c,$7e,$66,$42
        fcb $42,$a5,$ff,$7e,$3c,$7e,$66,$42
        fcb $42,$a5,$ff,$7e,$3c,$7e,$66,$42
        fcb $42,$a5,$ff,$7e,$3c,$7e,$66,$42
        fcb $77,$77,$dd,$dd,$77,$77,$dd,$dd
alternate fcb $38,$7c,$fe,$54,$38,$7c,$38,$24
altfly  fcb $81,$42,$3c,$24,$24,$3c,$42,$81
altbut  fcb $24,$24,$7e,$3c,$18,$3c,$24,$24
plane   fcb 0
tile    fcb 0
digit   fcb 0
temp    fcb 0
high    fcb 0
points  fdb 0
player  fdb 0
stage   fcb 0
gems    fcb 0
lives   fcb 0
tick    fcb 0
oldsync fcb 0
elapsed fcb 0
power   fcb 0
change  fcb 0
free    fcb 0
bio     fcb 0
flash   fcb 0
snap    fcb 0
sound   fcb 0
rng     fcb 177
turn    fcb 0
dir     fcb 0
debris  fcb 0
        include "zoom.asm"
splash  includebin "title.bin"
anim    includebin "anim.bin"
        include "classic.asm"
font    includebin "font.bin"
total   fcb 0
difficulty fcb 0
speed   fcb 0
packname fill 0,36
records equ *

