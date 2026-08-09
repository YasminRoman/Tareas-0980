x = 0:0.01:2*pi;
y = sin(x);

figure;
plot(x,y, 'linewidth', 2, 'color', 'b' );
grid on;
title ('Grafica de la funcion seno');
xlabel ('Angulo (en radianes)');
ylabel ('Amplitud');

z = input ('Ingrese un valor cualquiera: ', 's');
disp (['Ingresaste: ', z]);