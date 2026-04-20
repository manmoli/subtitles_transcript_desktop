from subtitlegen.subtitles.readability import reading_speed_cps, wrap_subtitle_text


def test_wrap_subtitle_text_balances_two_lines():
    wrapped = wrap_subtitle_text("Esta es una prueba sencilla para partir subtitulos en dos lineas")

    assert "\n" in wrapped
    assert all(len(line) <= 42 for line in wrapped.splitlines())


def test_reading_speed_cps():
    assert reading_speed_cps("Hola mundo", 1000) == 10

