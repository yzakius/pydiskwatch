DF_OUTPUT = """Filesystem      Size  Used Avail Use% Mounted on
/dev/vda1        40G   33G  5.0G  87% /
"""


def test_progresso_uma_linha_por_host_fora_do_terminal(
    pydiskwatch, monkeypatch, capsys
):
    monkeypatch.setattr(
        pydiskwatch.subprocess, "check_output", lambda cmd, text: DF_OUTPUT
    )

    pydiskwatch.get_disk_space_from_host_list(["user@a", "user@b"])

    captured = capsys.readouterr()
    assert captured.err == "1/2 user@a\n2/2 user@b\n"
    assert captured.out == ""


def test_progresso_aparece_antes_do_ssh(pydiskwatch, monkeypatch, capsys):
    def fake_check_output(cmd, text):
        assert capsys.readouterr().err == f"1/1 {cmd[1]}\n"
        return DF_OUTPUT

    monkeypatch.setattr(pydiskwatch.subprocess, "check_output", fake_check_output)

    pydiskwatch.get_disk_space_from_host_list(["user@a"])


def test_lista_vazia_nao_mostra_progresso(pydiskwatch, capsys):
    pydiskwatch.get_disk_space_from_host_list([])

    assert capsys.readouterr().err == ""


def test_barra_no_terminal_atualiza_na_mesma_linha(pydiskwatch, monkeypatch, capsys):
    monkeypatch.setattr(pydiskwatch.sys.stderr, "isatty", lambda: True)

    pydiskwatch.print_progress(1, 2, "user@a")
    pydiskwatch.print_progress(2, 2, "user@b")

    err = capsys.readouterr().err
    assert err == (
        "\r[##########----------] 1/2  user@a\033[K"
        "\r[####################] 2/2  user@b\033[K\n"
    )


def test_barra_no_terminal_sem_quebra_antes_do_fim(pydiskwatch, monkeypatch, capsys):
    monkeypatch.setattr(pydiskwatch.sys.stderr, "isatty", lambda: True)

    pydiskwatch.print_progress(3, 20, "user@c")

    err = capsys.readouterr().err
    assert err == "\r[###-----------------] 3/20  user@c\033[K"
    assert not err.endswith("\n")
