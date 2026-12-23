; The move list in English: text and ready-drawn letters come from bank !TEXT_BANK on (tools/movefont.py writes both).
; Applied by tools/movefont.py with asar; the original routine is described in docs/re/text.md.
;
; The game types a page cell by cell, each cell being one glyph of a font that stays in VRAM. That still happens, but the
; font cells $20-$BF now hold the page's own lines, drawn by the build: 32 cells (2 KB) for each of 5 lines, sent to VRAM
; just before the typing starts. So the timing, sounds and cursor are the game's own.

hirom

!cursor = $0EB0         ; monster under the cursor, 0-7
!line = $1CC1           ; free until the typing starts: then it is the text position
!queue_dma = $3BF1      ; source $18-1A, size $1B-1C, VRAM word address $1E-1F
!wait_frame = $C0FC57

; The reader takes its bytes from !TEXT (pointer table, then the pages) instead of $C0:1234.
org $C010BF : lda.l !TEXT,x
org $C010C4 : sbc.w #!TEXT&$FFFF
org $C00DCD : lda.l !TEXT,x
org $C010F8 : lda.l !TEXT-1,x
org $C0112F : lda.l !TEXT,x
org $C0114B : lda.l !TEXT-1,x
org $C01156 : lda.l !TEXT-1,x

; Between clearing the old page and typing the new one (A 8 bit, X/Y 16 bit).
org $C010B3
    jmp load_lines      ; was LDA !cursor : AND #$07
    nop #2
lines_loaded:

; The end of a name no longer moves the column on: after 13 cells it went from 31 to 32, and the blank that a line break
; writes there landed on the next row's first column, in the frame of the portrait.
org $C0114F : cmp #$FC      ; was CMP #$FE

; The place of the original text.
org $C01234
load_lines:
    stz.w !line
.next:
    stz $18             ; source: 16 KB a page, 2 KB a line
    lda.w !cursor
    and #$03
    asl #3
    clc
    adc.w !line
    asl #3
    sta $19
    lda.w !cursor
    and #$04
    lsr #2
    clc
    adc #!TILES>>16
    sta $1A
    stz $1B             ; size $800
    lda #$08
    sta $1C
    stz $1E             ; VRAM $4400 + $400 a line: font cell $20 on
    lda.w !line
    asl #2
    clc
    adc #$44
    sta $1F
    jsr !queue_dma
    jsl !wait_frame     ; one line a frame
    inc.w !line
    lda.w !line
    cmp #$05
    bcc .next
    lda.w !cursor
    and #$07
    jmp lines_loaded
assert pc() <= $C01633
