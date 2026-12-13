; Original layout: target, diamond, value, collected, seconds, score.
classic ldy #160
        ldb goal
        jsr amount
        ldb #58
        jsr wide
        ldb value
        lda gems
        cmpa goal
        blo regular
        ldb extra
regular jsr amount
        cmpy #172
        bhi longer
        ldy #172
        bra collected
longer  ldy #174
collected nop
        ldb gems
        jsr amount
        ldy #180
        ldb clock
        jsr triple
        ldy #188
        jmp score
amount  cmpb #100
        lblo pair
        lbra triple
wide    subb #48
        lda #16
        mul
        ldu #numbers
        leau d,u
        ldd ,u++
        std ,y
        ldd ,u++
        std 40,y
        ldd ,u++
        std 80,y
        ldd ,u++
        std 120,y
        ldd ,u++
        std 160,y
        ldd ,u++
        std 200,y
        ldd ,u++
        std 240,y
        ldd ,u++
        std 280,y
        leay 2,y
        rts
numbers includebin "numbers.bin"
