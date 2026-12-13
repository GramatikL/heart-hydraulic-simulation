# Memoria de cálculo (2022)

Transcripción de la memoria de cálculo entregada en el curso, con los valores
originales. Las observaciones de la revisión de 2026 están en el
[README](../README.md#2026-review) y se marcan aquí con **Nota 2026**.

## Consideraciones

* Corazón en posición horizontal ("acostado"), por lo que no hay diferencias de altura.
* Temperatura corporal de 37 °C.
* El corazón bombea 5,5 L por minuto a 80 pulsaciones por minuto.
* Agua en lugar de sangre.
* No se toman en cuenta huesos ni músculos en las pérdidas.
* Tuberías de polietileno, diámetro interior de 5,8 mm en todos los elementos.
* Factor de fricción de 0,1.
* Longitudes (se multiplican por 2 para el retorno): corazón–pulmones 3,5 cm,
  corazón–intestinos 40 cm, corazón–cerebro 20 cm, otros (músculos) 114 cm.

## Caudal y velocidad

$$A = \frac{\pi D^2}{4} = \frac{\pi (5{,}8\times10^{-3})^2}{4} = 26{,}421\times10^{-6}\ \text{m}^2$$

$$\frac{5{,}5\ \text{L}}{80\ \text{ppm}} = 0{,}06875\ \frac{\text{L}}{\text{ppm}}, \qquad \frac{80\ \text{ppm}}{60\ \text{s}} = 1{,}333\ \frac{\text{ppm}}{\text{s}}$$

$$Q = 0{,}06875 \cdot 1{,}333 = 0{,}0916\ \text{L/s} = 9{,}16\times10^{-5}\ \text{m}^3/\text{s}$$

$$V = \frac{Q}{A} = \frac{9{,}16\times10^{-5}}{26{,}421\times10^{-6}} = 3{,}467\ \text{m/s}$$

## Número de Reynolds

Interpolación lineal de la viscosidad a 37 °C:

| Temperatura | Viscosidad |
|---|---|
| 35 °C | 0,720×10⁻³ |
| 40 °C | 0,653×10⁻³ |
| 37 °C | 0,6932×10⁻³ |

$$Re = \frac{\rho V D}{\mu} = \frac{1000 \cdot 3{,}467 \cdot 5{,}8\times10^{-3}}{0{,}6932\times10^{-3}} = 2{,}90\times10^{4}$$

Con el número de Reynolds y el diagrama de Moody se toma $f = 0{,}1$.

> **Nota 2026.** Los valores de la tabla corresponden a la viscosidad
> dinámica del agua (Pa·s), que es la que va en esta fórmula; en el original
> se rotularon como viscosidad cinemática. Para tubo liso con
> $Re = 2{,}9\times10^4$, la correlación de Blasius da $f \approx 0{,}024$.

## Pérdidas en tuberías

$$h_L = f\,\frac{L}{D}\,\frac{V^2}{2g}$$

| Sección | $h_L$ (m) | kPa | Ida y vuelta (kPa) |
|---|---|---|---|
| Pulmones (0,035 m) | 0,3697 | 3,611 | 7,222 |
| Intestinos (0,40 m) | 4,225 | 41,331 | 82,662 |
| Cerebro (0,20 m) | 2,113 | 20,721 | 41,442 |
| Músculos (1,14 m) | 12,042 | 118,092 | no se usa |

## Pérdidas en accesorios

$$h_f = \frac{K V^2 \rho}{2000}\ \text{(kPa)}$$

* Válvula de globo, $K = 6$: $h_f = 36{,}06$ kPa; 4 válvulas: 144,24 kPa.
* Unión T, $K = 20f = 2$: $h_f = 12{,}02$ kPa; 6 uniones: 72,12 kPa.

## Pérdidas de la sección corporal (v4 a v1)

| Elemento | kPa |
|---|---|
| Intestinos | 82,662 |
| Cerebro | 41,442 |
| 2 uniones T | 24,04 |
| 1 válvula | 36,06 |
| **Total** | **184,204** |

> **Nota 2026.** Cerebro e intestinos son ramas en paralelo en el diagrama;
> sumarlas como si estuvieran en serie sobrestima la pérdida.

## Presiones adaptadas

La caída de 120 a 5 mmHg (115 mmHg) se iguala a la pérdida corporal:

$$\frac{184{,}204}{115/120} = 192{,}213\ \text{kPa}$$

| Presión (mmHg) | % | Presión (kPa) |
|---|---|---|
| 120 | 100,00 | 192,213 |
| 80 | 66,67 | 128,142 |
| 25 | 20,83 | 40,044 |
| 23 | 19,17 | 36,841 |
| 20 | 16,67 | 32,036 |
| 10 | 8,33 | 16,018 |
| 8 | 6,67 | 12,814 |
| 6 | 5,00 | 9,611 |
| 5 | 4,17 | 8,009 |
| 3 | 2,50 | 4,805 |

![Presiones adaptadas](img/adapted_pressures.png)

## Conservación de la energía

$$\frac{P_1}{\gamma} + \frac{V_1^2}{2g} + z_1 - h_R - h_L + h_A = \frac{P_2}{\gamma} + \frac{V_2^2}{2g} + z_2$$

Con velocidad y altura iguales, y $\gamma = \rho g = 9810$:

$$\frac{P_1}{\gamma} - h_L + h_A = \frac{P_2}{\gamma}$$

| Tramo | Ecuación | $h_A$ |
|---|---|---|
| v4 a v1 | $\frac{192{,}213}{9810} - 184{,}204 + h_A = \frac{8{,}009}{9810}$ | 184,185 kPa (1) |
| v1 a v2 | $\frac{8{,}009}{9810} - (36{,}06 + 12{,}02) + h_A = \frac{40{,}044}{9810}$ | 48,083 kPa (2) |
| v2 a v3 | $\frac{40{,}044}{9810} - (36{,}06 + 7{,}222) + h_A = \frac{8{,}009}{9810}$ | 43,278 kPa (3) |
| v3 a v4 | $\frac{8{,}009}{9810} - (36{,}06 + 12{,}02) + h_A = \frac{192{,}213}{9810}$ | 48,098 kPa (4) |

$h_{A1}$ y $h_{A4}$ corresponden a la bomba izquierda (ventrículo izquierdo) y
$h_{A2}$ y $h_{A3}$ a la bomba derecha (ventrículo derecho).

> **Nota 2026.** Aquí las presiones quedan en metros de columna (kPa ÷ 9810)
> mientras que las pérdidas están en kPa, por lo que cada $h_A$ resulta casi
> igual a la pérdida del tramo. Con unidades consistentes
> ($P_1 - h_L + h_A = P_2$, todo en kPa) y sin bomba en los tramos del cuerpo y
> los pulmones, el ventrículo derecho aporta ≈ 92 kPa y el izquierdo ≈ 233 kPa.
> El cálculo está en `heart_model.py`.
