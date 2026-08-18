function examenenoctab()
    global NOTAS_TXT SEPARADOR ...
           PESO_TAREAS PESO_P1 PESO_P2 PESO_P3 PESO_EXAMEN NOTA_MINIMA_APROBACION;

    NOTAS_TXT = "notas.txt";
    SEPARADOR = "|";

    PESO_TAREAS = 25;
    PESO_P1     = 16;
    PESO_P2     = 17;
    PESO_P3     = 17;
    PESO_EXAMEN = 25;
    NOTA_MINIMA_APROBACION = 61;

    % Bucle principal del menú
    while true
        imprimir_menu();
        opcion = strtrim(input("Seleccione una opción (1-4): ", "s"));

        switch opcion
            case "1"
                ingreso_datos_estudiante();
            case "2"
                mostrar_historial();
            case "3"
                dashboard_graficas();
            case "4"
                disp("Saliendo del programa. ¡Hasta luego!");
                break;
            otherwise
                disp("Opción no válida. Debe seleccionar un número entre 1 y 4.");
        end
    end
end

function valor = solicitar_texto(mensaje)
    while true
        valor = strtrim(input(mensaje, "s"));
        if ~isempty(valor)
            return;
        end
        disp("  [Error] El campo no puede estar vacío. Intente de nuevo.");
    end
end

function valor = solicitar_nota(mensaje, nota_maxima)
    while true
        entrada = strtrim(input(mensaje, "s"));
        valor = str2double(entrada);
        if isnan(valor)
            disp("  [Error] Debe ingresar un valor numérico (no letras). Intente de nuevo.");
            continue;
        end
        if valor < 0 || valor > nota_maxima
            fprintf("  [Error] La nota debe estar entre 0 y %d. Intente de nuevo.\n", nota_maxima);
            continue;
        end
        return;
    end
end

function res = redondeo_ingenieril(valor)
    entero = floor(valor);
    decimal = valor - entero;
    if decimal >= 0.5
        res = entero + 1;
    else
        res = entero;
    end
end

function nota_final = calcular_nota_final(tareas, p1, p2, p3, examen)
    suma_exacta = tareas + p1 + p2 + p3 + examen;
    nota_final = redondeo_ingenieril(suma_exacta);
end

function estado = determinar_estado(nota_final)
    global NOTA_MINIMA_APROBACION;
    if nota_final >= NOTA_MINIMA_APROBACION
        estado = "Aprobado";
    else
        estado = "Reprobado";
    end
end

function escribir_txt(registro)
    global NOTAS_TXT SEPARADOR;
    existe = exist(NOTAS_TXT, "file") == 2;

    fid = fopen(NOTAS_TXT, "a");
    if fid == -1
        error("No se pudo abrir el archivo para escritura.");
    end

    if ~existe
        campos = {"Carné", "Nombre", "Tareas", "Parcial1", "Parcial2", ...
                  "Parcial3", "ExamenFinal", "NotaFinal", "Estado", "Fecha"};
        fprintf(fid, "%s\n", strjoin(campos, SEPARADOR));
    end

    linea = sprintf("%s%s%s%s%.2f%s%.2f%s%.2f%s%.2f%s%.2f%s%d%s%s%s%s", ...
        registro.carne, SEPARADOR, ...
        registro.nombre, SEPARADOR, ...
        registro.tareas, SEPARADOR, ...
        registro.p1, SEPARADOR, ...
        registro.p2, SEPARADOR, ...
        registro.p3, SEPARADOR, ...
        registro.examen, SEPARADOR, ...
        registro.nota_final, SEPARADOR, ...
        registro.estado, SEPARADOR, ...
        registro.fecha);

    fprintf(fid, "%s\n", linea);
    fclose(fid);
end

function registros = leer_txt()
    global NOTAS_TXT SEPARADOR;
    registros = [];
    if exist(NOTAS_TXT, "file") ~= 2
        return;
    end

    fid = fopen(NOTAS_TXT, "r");
    if fid == -1
        return;
    end

    % Descartar cabecera
    fgetl(fid);
    idx = 1;

    while ~feof(fid)
        linea = strtrim(fgetl(fid));
        if isempty(linea)
            continue;
        end
        partes = strsplit(linea, SEPARADOR, "CollapseDelimiters", false);
        if length(partes) ~= 10
            continue;
        end

        registros(idx).carne      = partes{1};
        registros(idx).nombre     = partes{2};
        registros(idx).tareas     = str2double(partes{3});
        registros(idx).p1         = str2double(partes{4});
        registros(idx).p2         = str2double(partes{5});
        registros(idx).p3         = str2double(partes{6});
        registros(idx).examen     = str2double(partes{7});
        registros(idx).nota_final = str2double(partes{8});
        registros(idx).estado     = partes{9};
        registros(idx).fecha      = partes{10};
        idx = idx + 1;
    end
    fclose(fid);
end

function ingreso_datos_estudiante()
    global NOTAS_TXT PESO_TAREAS PESO_P1 PESO_P2 PESO_P3 PESO_EXAMEN;

    disp(" ");
    disp("--- Ingreso de Datos del Estudiante ---");
    carne  = solicitar_texto("Carné: ");
    nombre = solicitar_texto("Nombre: ");
    tareas = solicitar_nota(sprintf("Nota de Tareas (0-%d): ", PESO_TAREAS), PESO_TAREAS);
    p1     = solicitar_nota(sprintf("Nota de Parcial 1 (0-%d): ", PESO_P1), PESO_P1);
    p2     = solicitar_nota(sprintf("Nota de Parcial 2 (0-%d): ", PESO_P2), PESO_P2);
    p3     = solicitar_nota(sprintf("Nota de Parcial 3 (0-%d): ", PESO_P3), PESO_P3);
    examen = solicitar_nota(sprintf("Nota de Examen Final (0-%d): ", PESO_EXAMEN), PESO_EXAMEN);

    nota_final = calcular_nota_final(tareas, p1, p2, p3, examen);
    estado     = determinar_estado(nota_final);

    registro.carne      = carne;
    registro.nombre     = nombre;
    registro.tareas     = tareas;
    registro.p1         = p1;
    registro.p2         = p2;
    registro.p3         = p3;
    registro.examen     = examen;
    registro.nota_final = nota_final;
    registro.estado     = estado;
    registro.fecha      = datestr(now(), "yyyy-mm-dd HH:MM:SS");

    fprintf("\nNota final: %d puntos -> %s\n", nota_final, estado);

    escribir_txt(registro);
    fprintf("Registro guardado exitosamente en '%s'.\n", NOTAS_TXT);
end

function mostrar_historial()
    disp(" ");
    disp("--- Historial de Estudiantes Registrados ---");
    registros = leer_txt();

    if isempty(registros)
        disp("Aún no hay estudiantes registrados.");
        return;
    end

    fprintf("%-12s%-22s%8s%6s%6s%6s%8s%8s%12s\n", ...
            "Carné", "Nombre", "Tareas", "P1", "P2", "P3", "Examen", "Final", "Estado");
    disp(repmat("-", 1, 88));

    for i = 1:length(registros)
        r = registros(i);
        fprintf("%-12s%-22s%8.2f%6.2f%6.2f%6.2f%8.2f%8d%12s\n", ...
                r.carne, r.nombre, r.tareas, r.p1, r.p2, r.p3, ...
                r.examen, r.nota_final, r.estado);
    end
end


function dashboard_graficas()
    disp(" ");
    disp("--- Módulo de Analítica Visual ---");
    registros = leer_txt();

    if isempty(registros)
        disp("Aún no hay estudiantes registrados para graficar.");
        return;
    end

    grafica_rendimiento_individual(registros);
    grafica_indice_aprobacion(registros);
    grafica_desempeno_por_rubro(registros);
end

function grafica_rendimiento_individual(registros)
    global NOTA_MINIMA_APROBACION;
    n = length(registros);
    etiquetas = cell(1, n);
    notas = zeros(1, n);

    for i = 1:n
        etiquetas{i} = registros(i).nombre;
        notas(i) = registros(i).nota_final;
    end

    figure("Name", "Rendimiento Individual", "NumberTitle", "off");
    bar(1:n, notas, "FaceColor", [0.27, 0.51, 0.71]);
    hold on;
    line([0, n + 1], [NOTA_MINIMA_APROBACION, NOTA_MINIMA_APROBACION], ...
         "Color", "red", "LineStyle", "--", "LineWidth", 1.5);
    hold off;

    set(gca, "XTick", 1:n, "XTickLabel", etiquetas, "XTickLabelRotation", 45);
    xlabel("Estudiante");
    ylabel("Nota Final");
    title("Análisis de Rendimiento Individual");
    legend("Nota Final", sprintf("Nota mínima (%d)", NOTA_MINIMA_APROBACION), "Location", "northeast");
    grid on;
end

function grafica_indice_aprobacion(registros)
    aprobados = sum(strcmp({registros.estado}, "Aprobado"));
    reprobados = length(registros) - aprobados;

    figure("Name", "Índice de Aprobación", "NumberTitle", "off");
    pie([aprobados, reprobados], {"Aprobado", "Reprobado"});
    colormap([0.24 0.70 0.44; 0.80 0.36 0.36]);
    title("Índice de Aprobación del Curso");
end

function grafica_desempeno_por_rubro(registros)
    prom_tareas = mean([registros.tareas]);
    prom_p1     = mean([registros.p1]);
    prom_p2     = mean([registros.p2]);
    prom_p3     = mean([registros.p3]);
    prom_examen = mean([registros.examen]);

    valores = [prom_tareas, prom_p1, prom_p2, prom_p3, prom_examen];
    rubros = {"Tareas", "Parcial 1", "Parcial 2", "Parcial 3", "Examen Final"};

    figure("Name", "Desempeño por Rubro", "NumberTitle", "off");
    bar(1:5, valores, "FaceColor", [1.0, 0.55, 0.0]);
    set(gca, "XTick", 1:5, "XTickLabel", rubros);
    xlabel("Rubro de Evaluación");
    ylabel("Promedio del Grupo");
    title("Análisis de Desempeño por Rubro");
    grid on;
end

function imprimir_menu()
    disp(" ");
    disp("=====================================================");
    disp("   SISTEMA DE ANALÍTICA ACADÉMICA (Octave)");
    disp("=====================================================");
    disp("1. Ingreso de Datos del Estudiante");
    disp("2. Historial de Datos");
    disp("3. Módulo de Analítica Visual (Dashboard de Gráficas)");
    disp("4. Salir del programa");
    disp("-----------------------------------------------------");
end