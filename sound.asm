; MO6 PIA PB0. Each pair is a half-period delay and a cycle count.
; Keep in-game bursts short. Only title and transitions play long phrases.
audio   ldb sound
        beq quiet
        clr sound
        ldx #digfx
        cmpb #1
        beq playfx
        ldx #rockfx
        cmpb #2
        beq playfx
        ldx #boomfx
        cmpb #6
        beq playfx
        ldx #gemfx
        cmpb #12
        beq playfx
        ldx #gatefx
playfx  clr canstop
phrase  ldd ,x++
        tsta
        beq quiet
        sta period
cycle   lda #1
        sta keys
        lda period
pulse   deca
        bne pulse
        clr keys
        lda period
pulse2  deca
        bne pulse2
        decb
        bne cycle
        tst canstop
        beq phrase
        jsr space
        bmi phrase
quiet   rts
theme   lda #1
        sta canstop
        ldx #music
        jmp phrase
canstop fcb 0
period  fcb 0
digfx   fcb 27,3,69,2,43,3,0,0
rockfx  fcb 135,2,202,3,246,2,0,0
gemfx   fcb 56,10,37,16,28,17,0,0
gatefx  fcb 73,19,56,24,46,29,34,50,0,0
boomfx  fcb 34,4,125,2,71,3,179,3,91,3,249,4,0,0
lost    fcb 75,40,89,34,101,32,120,26,153,23,202,36,0,0
wonfx   fcb 105,45,82,56,68,67,51,95,68,45,51,159,0,0
music   fcb 105,70,68,70,54,87,51,185,68,70,82,56
        fcb 92,99,61,78,51,93,45,205,61,78,82,56
        fcb 105,70,68,70,54,87,51,92,45,104,40,116
        fcb 45,104,51,92,54,87,68,139,82,56,105,141,0,0
