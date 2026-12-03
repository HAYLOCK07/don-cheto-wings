-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost
-- Tiempo de generación: 03-12-2026 a las 20:03:14
-- Versión del servidor: 10.4.28-MariaDB
-- Versión de PHP: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `don_cheto_wings`
--
CREATE DATABASE IF NOT EXISTS `don_cheto_wings` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `don_cheto_wings`;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `bitacora_auditoria`
--

CREATE TABLE `bitacora_auditoria` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `modulo` varchar(60) NOT NULL,
  `accion` varchar(255) NOT NULL,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `bitacora_auditoria`
--

INSERT INTO `bitacora_auditoria` (`id`, `usuario_id`, `modulo`, `accion`, `creado_en`) VALUES
(1, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 03:08:10'),
(2, 2, 'CAJA', 'Cobró pedido #11 por $140.00 (EFECTIVO)', '2026-12-01 03:08:20'),
(3, 2, 'CAJA', 'Cobró pedido #10 por $130.00 (TRANSFERENCIA)', '2026-12-01 03:08:25'),
(4, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:08:42'),
(5, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 03:10:17'),
(6, 2, 'POS', 'Creó pedido #13 por $30.00 (desc. $0.00)', '2026-12-01 03:10:21'),
(7, 2, 'CAJA', 'Cobró pedido #13 por $30.00 (EFECTIVO)', '2026-12-01 03:10:24'),
(8, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:10:31'),
(9, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:10:42'),
(10, 5, 'COCINA', 'Pedido #13 cambió a PREPARANDO', '2026-12-01 03:10:44'),
(11, 5, 'COCINA', 'Pedido #12 cambió a PREPARANDO', '2026-12-01 03:10:45'),
(12, 5, 'COCINA', 'Pedido #11 cambió a PREPARANDO', '2026-12-01 03:10:45'),
(13, 5, 'COCINA', 'Pedido #11 cambió a LISTO', '2026-12-01 03:10:46'),
(14, 5, 'COCINA', 'Pedido #11 cambió a ENTREGADO', '2026-12-01 03:10:46'),
(15, 5, 'COCINA', 'Pedido #12 cambió a LISTO', '2026-12-01 03:10:47'),
(16, 5, 'COCINA', 'Pedido #12 cambió a ENTREGADO', '2026-12-01 03:10:48'),
(17, 5, 'COCINA', 'Pedido #13 cambió a LISTO', '2026-12-01 03:10:48'),
(18, 5, 'COCINA', 'Pedido #13 cambió a ENTREGADO', '2026-12-01 03:10:49'),
(19, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:10:55'),
(20, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:11:00'),
(21, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:21:13'),
(22, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:21:25'),
(23, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:21:32'),
(24, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:21:36'),
(25, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 03:21:41'),
(26, 2, 'POS', 'Creó pedido #14 por $30.00 (desc. $0.00)', '2026-12-01 03:21:43'),
(27, 2, 'CAJA', 'Cobró pedido #14 por $30.00 (EFECTIVO)', '2026-12-01 03:21:46'),
(28, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:21:54'),
(29, 1, 'INSUMOS', 'Abasteció +4.0 al insumo ID #5', '2026-12-01 03:22:47'),
(30, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:24:14'),
(31, 1, 'INSUMOS', 'Abasteció +1.0 al insumo ID #4', '2026-12-01 03:25:13'),
(32, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 03:25:59'),
(33, 5, 'COCINA', 'Pedido #14 cambió a PREPARANDO', '2026-12-01 03:26:01'),
(34, 5, 'COCINA', 'Pedido #14 cambió a LISTO', '2026-12-01 03:26:02'),
(35, 5, 'COCINA', 'Pedido #14 cambió a ENTREGADO', '2026-12-01 03:26:03'),
(36, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 03:26:09'),
(37, 1, 'USUARIOS', 'Creó empleado \'salas\' con rol CAJERO', '2026-12-01 04:22:27'),
(38, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 04:23:00'),
(39, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 04:23:09'),
(40, 2, 'POS', 'Creó pedido #15 por $442.00 (desc. $78.00)', '2026-12-01 04:23:24'),
(41, 2, 'CAJA', 'Cobró pedido #15 por $442.00 (TARJETA)', '2026-12-01 04:23:29'),
(42, 6, 'AUTH', 'Inicio de sesión (CAJERO)', '2026-12-01 04:23:48'),
(43, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 04:24:10'),
(44, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 04:24:19'),
(45, 5, 'COCINA', 'Pedido #15 cambió a PREPARANDO', '2026-12-01 04:24:21'),
(46, 5, 'COCINA', 'Pedido #15 cambió a LISTO', '2026-12-01 04:24:21'),
(47, 5, 'COCINA', 'Pedido #15 cambió a ENTREGADO', '2026-12-01 04:24:22'),
(48, 5, 'AUTH', 'Inicio de sesión (COCINERO)', '2026-12-01 04:24:26'),
(49, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 04:24:34'),
(50, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 04:26:05'),
(51, 2, 'POS', 'Creó pedido #16 por $65.00 (desc. $0.00)', '2026-12-01 04:26:14'),
(52, 2, 'CAJA', 'Cobró pedido #16 por $65.00 (EFECTIVO)', '2026-12-01 04:26:17'),
(53, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 04:26:26'),
(54, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 04:41:28'),
(55, 2, 'AUTH', 'Inicio de sesión (EMPLEADO)', '2026-12-01 15:59:06'),
(56, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 15:59:30'),
(57, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 23:09:07'),
(58, 1, 'AUTH', 'Inicio de sesión (ADMIN)', '2026-12-01 23:16:06');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clientes`
--

CREATE TABLE `clientes` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `telefono` varchar(30) DEFAULT NULL,
  `correo` varchar(120) DEFAULT NULL,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `clientes`
--

INSERT INTO `clientes` (`id`, `nombre`, `telefono`, `correo`, `creado_en`) VALUES
(1, 'andres nieves', '2289458712', 'andr344e@gmail.com', '2026-11-24 21:22:58');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `historial_sad`
--

CREATE TABLE `historial_sad` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `metodo` enum('MONTE_CARLO','PEARSON','MATRIZ_RIESGOS','CHATBOT_IA') NOT NULL,
  `parametros_entrada` text DEFAULT NULL,
  `resultado_resumen` text NOT NULL,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `historial_sad`
--

INSERT INTO `historial_sad` (`id`, `usuario_id`, `metodo`, `parametros_entrada`, `resultado_resumen`, `creado_en`) VALUES
(1, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $71,915.22 (P10: $49,407.15 / P90: $95,792.60), Utilidad neta estimada $30,790.37.', '2026-11-24 18:55:21'),
(2, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola hay datos disponibles por ahora?\"}', 'Error al conectar con Gemini API (400 INVALID_ARGUMENT. {\'error\': {\'code\': 400, \'message\': \'API key not valid. Please pass a valid API key.\', \'status\': \'INVALID_ARGUMENT\', \'details\': [{\'@type\': \'type.googleapis.com/google.rpc.ErrorInfo\', \'reason\': \'API_KEY_INVALID\', \'domain\': \'googleapis.com\', \'metadata\': {\'service\': \'generativelanguage.googleapis.com\'}}, {\'@type\': \'type.googleapis.com/google.rpc.LocalizedMessage\', \'locale\': \'en-US\', \'message\': \'', '2026-11-24 18:55:45'),
(3, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola asistente\"}', 'Error al conectar con Gemini API (<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1082)>).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análi', '2026-11-24 20:14:07'),
(4, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Error al conectar con Gemini API (<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1082)>).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análi', '2026-11-24 20:14:31'),
(5, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Error al conectar con Gemini API (<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1082)>).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análi', '2026-11-24 20:14:43'),
(6, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Error HTTP 404 de Gemini API: {\n  \"error\": {\n    \"code\": 404,\n    \"message\": \"This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.8-flash for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/docs/get-started).\",\n    \"status\": \"NOT_FOUND\"\n  }\n}\n\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 ', '2026-11-24 20:19:03'),
(7, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Error HTTP 503 de Gemini API: {\n  \"error\": {\n    \"code\": 503,\n    \"message\": \"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.\",\n    \"status\": \"UNAVAILABLE\"\n  }\n}\n\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o ce', '2026-11-24 20:21:32'),
(8, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola asistente\"}', 'Error al conectar con Gemini API (The read operation timed out).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análisis SAD ejecutados: [{\'metodo\': \'MONTE_CARLO\', \'resultado_resumen\': \'Monte Carlo (10000 iter, 30d): ', '2026-11-24 20:22:16'),
(9, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola asistente\"}', 'Aviso temporal de red/IA (HTTP 404 (gemini-3.0-flash): {\n  \"error\": {\n    \"code\": 404,\n    \"message\": \"models/gemini-3.0-flash is not found for API version v1beta, or is not supported for generateContent. Call ModelService.ListModels to see the list of available models and their supported methods.\",\n    \"status\": \"NOT_FOUND\"\n  }\n}\n).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00', '2026-11-24 20:24:17'),
(10, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola asistente\"}', 'Hola. Soy el Asistente Estratégico de Inteligencia Artificial del Sistema de Apoyo a Decisiones (SAD) de **Don Cheto Wings**. \n\nActualmente, el restaurante se encuentra en fase de arranque operativo sin registros de ventas acumuladas ($0.00 MXN) ni productos vendidos. Todos los insumos se encuentran en niveles óptimos.\n\nSegún la última proyección de **Monte Carlo (10,000 iteraciones a 30 días)** ejecutada el 24 de noviembre de 2026:\n* **Ingreso e', '2026-11-24 20:28:06'),
(11, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola amigo\"}', '¡Hola! Soy el Asistente Estratégico de Inteligencia Artificial del Sistema de Apoyo a Decisiones (SAD) de **Don Cheto Wings**. \n\nActualmente nos encontramos en fase de lanzamiento operativo. A continuación, el reporte ejecutivo basado en nuestros datos en tiempo real:\n\n* **Ventas Acumuladas:** 0 pedidos pagados ($0.00 MXN).\n* **Inventario:** 100% de los insumos en nivel óptimo (sin alertas).\n* **Proyección Financiera (Simulación Monte Carlo a 30 ', '2026-11-24 20:30:41'),
(12, 1, 'CHATBOT_IA', '{\"pregunta\": \"excelente puedo consultar cuando tenga datos contigo verdad?\"}', 'Aviso temporal de red/IA (HTTP 503 (gemini-3.8-flash)).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análisis SAD ejecutados: [{\'metodo\': \'MONTE_CARLO\', \'resultado_resumen\': \'Monte Carlo (10000 iter, 30d): Ingreso e', '2026-11-24 20:31:21'),
(13, 1, 'CHATBOT_IA', '{\"pregunta\": \"estas teniendo problemas de red?\"}', 'No tengo reportes ni registros de problemas de red. Mis', '2026-11-24 20:32:14'),
(14, 1, 'CHATBOT_IA', '{\"pregunta\": \"sabes el contexto de tu trabajo dentro de aqui?\"}', 'Aviso temporal de red/IA (HTTP 503 (gemini-3.8-flash)).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análisis SAD ejecutados: [{\'metodo\': \'MONTE_CARLO\', \'resultado_resumen\': \'Monte Carlo (10000 iter, 30d): Ingreso e', '2026-11-24 20:32:40'),
(15, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué decisiones recomiendas según los últimos análisis SAD ejecutados?\"}', 'Aviso temporal de red/IA (The read operation timed out).\n\nResumen local:\nNegocio: Restaurante Don Cheto Wings.\nVentas acumuladas: 0 pedidos pagados, ingresos totales $0.00 MXN, ticket promedio $0.00 MXN.\nProductos más vendidos: Sin ventas registradas aún.\nInsumos en alerta o cerca del mínimo: Todos los insumos en nivel óptimo.\nÚltimos análisis SAD ejecutados: [{\'metodo\': \'MONTE_CARLO\', \'resultado_resumen\': \'Monte Carlo (10000 iter, 30d): Ingreso ', '2026-11-24 20:33:40'),
(16, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', '¡Hola! Bienvenido al Sistema de Apoyo a Decisiones (SAD) de **Don Cheto Wings**. \n\nAquí tienes el estado operativo actual y la proyección estratégica:\n\n* **Desempeño Comercial:** 0 pedidos pagados, ingresos totales de $0.00 MXN y ticket promedio de $0.00 MXN (sin ventas registradas aún).\n* **Inventario:** Todos los insumos se encuentran en niveles óptimos (sin alertas de stock mínimo).\n* **Proyección Financiera (Simulación Monte Carlo a 30 días):', '2026-11-24 20:40:21'),
(17, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', '**Reporte Ejecutivo - Don Cheto Wings**\n\n*   **Estado de Ventas:** \n    *   Pedidos pagados: 0\n    *   Ingresos totales: $0.00 MXN\n    *   Ticket promedio: $0.00 MXN\n    *   Productos más vendidos: Sin registros actuales.\n    *   *Proyección (Modelo Monte Carlo 30 días):* Ingreso esperado de $71,915.22 MXN (Rango P10-P90: $49,407.15 - $95,792.60) con una utilidad neta estimada de $30,790.37 MXN.\n\n*   **Estado de Inventario:** \n    *   Insumos crí', '2026-11-24 20:41:00'),
(18, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué decisiones recomiendas según los últimos análisis SAD ejecutados?\"}', 'Basado en el último análisis SAD ejecutado (Simulación de Monte Carlo a 30 días), estas son las recomendaciones estratégicas y operativas:\n\n1. **Preparación Financiera y Operativa:** \n   * El modelo proyecta un ingreso esperado de **$71,915.22 MXN** (con un rango conservador P10 de $49,407.15 MXN y optimista P90 de $95,792.60 MXN) y una utilidad neta estimada de **$30,790.37 MXN**. \n   * **Acción:** Alinear el presupuesto de compras y personal a ', '2026-11-24 20:41:09'),
(19, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué insumos debemos resurtir con mayor urgencia esta semana?\"}', '**Reporte de Inteligencia Estratégica - SAD**\n\n**Estado de Insumos:**\nActualmente **todos los insumos se encuentran en nivel óptimo**. No existen', '2026-11-24 20:41:15'),
(20, 1, 'CHATBOT_IA', '{\"pregunta\": \"como estas asistente\"}', 'Análisis Ejecutivo · Don Cheto Wings (Motor Analítico SAD):\n\n1. Desempeño Comercial: Se registran 0 pedidos cobrados con ingresos acumulados de $0.00 MXN y un ticket promedio de $0.00 MXN. Productos líderes: sin ventas registradas aún.\n2. Control de Inventario: todos los insumos se mantienen por encima del stock mínimo.\n3. Proyección y Modelos SAD: Monte Carlo (10000 iter, 30d): Ingreso esperado $71,915.22 (P10: $49,407.15 / P90: $95,792.60), Uti', '2026-11-24 20:41:55'),
(21, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola asistente\"}', '¡Hola! Soy el Asistente Estratégico del Sistema de Apoyo a Decisiones (SAD) de **Don Cheto Wings**. \n\nActualmente, el restaurante se encuentra en fase inicial de operación con **0 pedidos pagados** e **ingresos de $0.00 MXN**. Todos los insumos se encuentran en nivel óptimo y sin alertas de stock.\n\nBasado en la última corrida del modelo predictivo **Monte Carlo** (10,000 iteraciones a 30 días), las proyecciones financieras son las siguientes:\n*  ', '2026-11-24 20:58:46'),
(22, 1, 'CHATBOT_IA', '{\"pregunta\": \"que tal asistente\"}', 'Buen día, Administrador. Como su Asistente Estratégico del SAD para **Don Cheto Wings**, presento el estado actual y las proyecciones del negocio:\n\n**Estado de Operaciones Actual:**\n*   **Ventas:** $0.00 MXN (0 pedidos registrados).\n*   **Inventario:** Niveles óptimos en todos los insumos.\n*   **Ticket Promedio:** $0.00 MXN.\n\n**Análisis Estratégico (Simulación Monte Carlo):**\nA pesar de no contar con ventas históricas, la última simulación (10,00', '2026-11-24 21:03:41'),
(23, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $71,628.95 (P10: $49,573.27 / P90: $95,566.22), Utilidad neta estimada $30,667.80.', '2026-11-24 21:06:10'),
(24, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', '**Informe Ejecutivo: Estado Actual de Operaciones - Don Cheto Wings**\n\nA la atención del Administrador,\n\nBasado en los datos en tiempo real del Sistema de Apoyo a Decisiones (SAD), presento el estado actual del negocio:\n\n**1. Estado de Ventas:**\n*   **Ventas Acumuladas:** $0.00 MXN.\n*   **Volumen de Pedidos:** 0 pedidos pagados.\n*   **Ticket Promedio:** $0.00 MXN.\n*   **Productos:** Sin registros de desplazamiento comercial hasta el momento.\n\n**2', '2026-11-24 21:06:22'),
(25, 1, 'CHATBOT_IA', '{\"pregunta\": \"estamos en etapa de pruebas que es lo que identificas\"}', '**Informe Ejecutivo de Situación: Etapa de Pruebas - Don Cheto Wings**\n\nComo Asistente Estratégico del SAD, identifico los siguientes puntos clave basados en el estado actual del sistema:\n\n**1. Diagnóstico Operativo Actual (Línea Base)**\n*   **Ventas y Tracción:** Actualmente el sistema registra **0 pedidos** e ingresos de **$0.00 MXN**. Esto confirma que el flujo transaccional está en fase de configuración o espera de apertura.\n*   **Inventarios', '2026-11-24 21:06:52'),
(26, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $43,822.29 (P10: $30,124.48 / P90: $58,086.20), Utilidad neta estimada $18,762.43.', '2026-11-24 21:29:29'),
(27, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', '**Informe Ejecutivo de Situación: Don Cheto Wings**\n\nA continuación, se presenta el estado actual del negocio basado en los datos del Sistema de Apoyo a Decisiones (SAD):\n\n**1. Estado de Ventas**\n*   **Ventas Totales:** $195.00 MXN.\n*   **Volumen:** 2 pedidos pagados.\n*   **Ticket Promedio:** $97.50 MXN.\n*   **Producto Líder:** Papas Gajo Sazonadas (3 unidades vendidas).\n\n**2. Estado de Inventario Crítico**\n*   **Nivel de Alerta:** **Óptimo.** Ac', '2026-11-24 21:29:38'),
(28, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $71,537.60 (P10: $49,103.12 / P90: $95,435.35), Utilidad neta estimada $30,628.69.', '2026-11-25 00:18:22'),
(29, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 00:18:26'),
(30, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 00:18:29'),
(31, 1, 'MONTE_CARLO', '{\"iteraciones\": 1000, \"dias\": 30}', 'Monte Carlo (1000 iter, 30d): Ingreso esperado $71,346.83 (P10: $49,783.33 / P90: $93,892.17), Utilidad neta estimada $30,547.01.', '2026-11-25 00:18:41'),
(32, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', 'Estimado Administrador,\n\nComo Asistente Estratégico del SAD de **Don Cheto Wings**, presento el estado actual de la operación con base en los datos reales del sistema:\n\n### 1. Estado de Ventas\n*   **Ventas Totales:** $475.00 MXN (acumulado de 3 pedidos pagados).\n*   **Ticket Promedio:** $158.33 MXN.\n*   **Productos Estrella:** \n    1. Refresco 600ml (5 unidades).\n    2. Papas Gajo Sazonadas (3 unidades).\n    3. Orden Boneless Buffalo 250g (1 unid', '2026-11-25 00:19:00'),
(33, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Hola. Soy el Asistente Estratégico del SAD de **Don Cheto Wings**. A continuación, presento el resumen ejecutivo del estado actual del negocio basado en los últimos datos analizados:\n\n**Estado de Ventas Actual:**\n*   **Ingresos totales:** $475.00 MXN (3 pedidos pagados).\n*   **Ticket promedio:** $158.33 MXN.\n*   **Productos estrella:** Refresco 600ml (5 unidades) y Papas Gajo Sazonadas (3 unidades).\n\n**Proyecciones y Análisis Estratégico:**\n*   *', '2026-11-25 00:19:13'),
(34, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $71,246.45 (P10: $49,079.84 / P90: $95,164.54), Utilidad neta estimada $30,504.04.', '2026-11-25 00:22:19'),
(35, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 00:22:22'),
(36, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 00:22:25'),
(37, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Hola. Soy tu Asistente Estratégico del SAD de **Don Cheto Wings**. A continuación, presento el estado actual del negocio basado en los últimos análisis:\n\n**Estado Operativo Actual:**\n*   **Ventas:** Se han procesado 3 pedidos pagados, generando un ingreso total de **$475.00 MXN**.\n*   **Ticket Promedio:** $158.33 MXN.\n*   **Inventario:** Todos los insumos se encuentran en **nivel óptimo**; no hay alertas de reabastecimiento inmediatas.\n\n**Rendimi', '2026-11-25 00:22:37'),
(38, 1, 'CHATBOT_IA', '{\"pregunta\": \"hola\"}', 'Hola, administrador. Soy tu Asistente Estratégico del SAD de **Don Cheto Wings**. A continuación, presento el estado actual del negocio basado en los últimos datos y análisis ejecutados:\n\n### **Resumen Ejecutivo de Operaciones**\n*   **Ventas Actuales:** Se han procesado **3 pedidos** con un ingreso total de **$475.00 MXN**.\n*   **Ticket Promedio:** $158.33 MXN.\n*   **Desempeño de Productos:** El volumen de ventas está liderado por complementos:\n ', '2026-11-25 00:43:37'),
(39, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 17:04:42'),
(40, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 17:04:52'),
(41, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $86,423.17 (P10: $59,435.10 / P90: $115,157.36), Utilidad neta estimada $37,001.92.', '2026-11-25 17:04:59'),
(42, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 19:43:24'),
(43, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 19:43:26'),
(44, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $86,682.63 (P10: $59,283.49 / P90: $115,498.10), Utilidad neta estimada $37,113.01.', '2026-11-25 19:43:28'),
(45, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $86,818.13 (P10: $59,817.91 / P90: $114,624.45), Utilidad neta estimada $37,171.02.', '2026-11-25 23:41:05'),
(46, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 23:41:09'),
(47, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 23:41:17'),
(48, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', 'Estimado Administrador,\n\nComo Asistente Estratégico del SAD de **Don Cheto Wings**, presento el estado actual de la operación con base en los datos en tiempo real:\n\n### 1. Estado de Ventas\n*   **Ingresos Totales:** $1,350.00 MXN.\n*   **Volumen de Operación:** 7 pedidos pagados.\n*   **Ticket Promedio:** $192.86 MXN.\n*   **Productos Estrella:** \n    1. Orden Boneless Buffalo (7 unidades).\n    2. Refresco 600ml (6 unidades).\n    3. Papas Gajo Sazona', '2026-11-25 23:41:39'),
(49, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $113,936.98 (P10: $78,831.44 / P90: $152,801.74), Utilidad neta estimada $48,781.91.', '2026-11-25 23:57:54'),
(50, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-25 23:58:07'),
(51, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-25 23:58:13'),
(52, 1, 'CHATBOT_IA', '{\"pregunta\": \"cuantos empleados existen en el sistema\"}', 'Basado exclusivamente en la información proporcionada en el sistema, **no se dispone de datos sobre el número de empleados**.\n\nLos registros actuales del SAD se centran en métricas de ventas, inventarios y análisis predictivos. Para obtener esta cifra, es necesario consultar el módulo de Recursos Humanos o Gestión de Personal, ya que no está incluida en el resumen de datos estratégicos actual.', '2026-11-25 23:59:12'),
(53, 1, 'CHATBOT_IA', '{\"pregunta\": \"que producto se vendió mas hoy\"}', 'De acuerdo con los registros actuales del Sistema de Apoyo a Decisiones (SAD), el producto con mayor volumen de ventas es:\n\n**Producto Líder:**\n*   **Orden Boneless Buffalo (250g):** 11 unidades vendidas.\n\n**Contexto Complementario:**\nEste producto encabeza el ranking de ventas, seguido por el **Refresco 600ml** (6 unidades) y las **Papas Gajo Sazonadas** (4 unidades). El desempeño de los Boneless Buffalo es el principal motor del ticket promedio', '2026-11-26 00:00:42'),
(54, 1, 'CHATBOT_IA', '{\"pregunta\": \"tengo insumos suficientes para seguir preparando\"}', '**Informe Ejecutivo de Disponibilidad de Insumos - Don Cheto Wings**\n\n**Estatus:** **ÓPTIMO**\n\nAfirmativo, Administrador. Basado en los datos actuales del Sistema de Apoyo a Decisiones (SAD), usted cuenta con insumos suficientes para continuar la operación sin interrupciones.\n\n**Puntos clave del análisis:**\n\n1.  **Nivel de Inventario:** El reporte indica que **todos los insumos se encuentran en nivel óptimo**. No existen alertas de stock mínimo n', '2026-11-26 00:01:45'),
(55, 1, 'CHATBOT_IA', '{\"pregunta\": \"cual producto se vende menos\"}', 'Basado en los datos actuales del Sistema de Apoyo a Decisiones (SAD) de **Don Cheto Wings**, la respuesta es la siguiente:\n\n**Producto con menor volumen de ventas (dentro del registro de ventas):**\n*   **Papas Gajo Sazonadas:** 4 unidades.\n\n**Análisis Ejecutivo:**\nDentro del listado de productos con ventas registradas, las **Papas Gajo Sazonadas** presentan el desempeño más bajo en comparación con la Orden Boneless Buffalo (11 unidades) y el Refr', '2026-11-26 00:02:24'),
(56, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-26 00:08:42'),
(57, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-26 00:08:44'),
(58, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $114,216.16 (P10: $79,072.63 / P90: $151,550.01), Utilidad neta estimada $48,901.44.', '2026-11-26 03:48:22'),
(59, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-26 03:48:41'),
(60, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-26 03:48:52'),
(61, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué insumos debemos resurtir con mayor urgencia esta semana?\"}', 'Estimado Administrador,\n\nBasado en los datos actuales del Sistema de Apoyo a Decisiones (SAD) para **Don Cheto Wings**, la respuesta a su consulta es la siguiente:\n\n**Estatus de Inventario:**\nActualmente, **no existe urgencia de resurtido**. El reporte indica que **todos los insumos se encuentran en nivel óptimo**, con cero factores críticos detectados en la Matriz de Riesgos.\n\n**Recomendación Estratégica:**\nAunque los niveles son óptimos, para m', '2026-11-26 03:49:29'),
(62, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $114,118.84 (P10: $78,420.54 / P90: $151,484.26), Utilidad neta estimada $48,859.77.', '2026-11-26 14:00:30'),
(63, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-26 14:01:06'),
(64, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-11-26 14:01:44'),
(65, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué insumos debemos resurtir con mayor urgencia esta semana?\"}', 'De acuerdo con los datos actuales del Sistema de Apoyo a Decisiones (SAD), esta es la situación de sus suministros:\n\n**Estado de Inventarios:**\n*   **Urgencia inmediata:** **Ninguna.** El reporte indica que todos los insumos se encuentran actualmente en **nivel óptimo**. No existen alertas de suministros por debajo del mínimo crítico.\n\n**Análisis de Proyección y Consumo:**\nAunque no hay una urgencia por desabasto, la estrategia de resurtido preve', '2026-11-26 14:02:53'),
(66, 1, 'CHATBOT_IA', '{\"pregunta\": \"que productos recomiendas reponer primero?\"}', 'Basado en el análisis de datos del SAD para **Don Cheto Wings**, presento la recomendación estratégica de reposición:\n\n### **Estado Actual de Inventarios**\n*   **Estatus:** Óptimo. No existen insumos en niveles críticos o de alerta según el último reporte.\n*   **Riesgos:** 0 factores críticos detectados en la Matriz de Riesgos.\n\n### **Recomendación de Reposición Prioritaria (Basada en Desplazamiento)**\nAunque los niveles son óptimos, para mantene', '2026-11-26 14:03:50'),
(67, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-11-27 01:03:31'),
(68, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Qué decisiones recomiendas según los últimos análisis SAD ejecutados?\"}', 'Estimado Administrador,\n\nTras analizar los datos actuales y los resultados de los últimos modelos del Sistema de Apoyo a Decisiones (SAD) para **Don Cheto Wings**, presento las siguientes recomendaciones estratégicas:\n\n### 1. Optimización de Promociones (Basado en Análisis Pearson)\nEl análisis muestra una correlación positiva muy fuerte (**r = 0.9844**) entre los descuentos y las ventas. \n*   **Decisión:** Implementar campañas de descuentos contr', '2026-11-27 01:13:19'),
(69, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d | base 4d, ~3.0 ped/día): Ingreso esperado $26,642.97 (P10: $4,551.60 / P90: $47,934.54), Utilidad neta estimada $11,407.14.', '2026-12-01 03:09:21'),
(70, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-12-01 03:09:24'),
(71, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-12-01 03:09:26'),
(72, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d | base 4d, ~3.5 ped/día): Ingreso esperado $30,091.72 (P10: $3,465.81 / P90: $56,672.92), Utilidad neta estimada $12,883.71.', '2026-12-01 03:24:40'),
(73, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d | base 4d, ~3.5 ped/día): Ingreso esperado $29,602.21 (P10: $3,437.65 / P90: $56,029.06), Utilidad neta estimada $12,674.13.', '2026-12-01 03:24:58'),
(74, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', '**Informe Ejecutivo de Estatus: Don Cheto Wings**\n\nDe acuerdo con los datos procesados por el Sistema de Apoyo a Decisiones (SAD), este es el estado actual del negocio:\n\n### 1. Estado de Ventas\n*   **Ingresos Totales:** $3,632.00 MXN.\n*   **Volumen de Operación:** 16 pedidos pagados.\n*   **Ticket Promedio:** $227.00 MXN.\n*   **Desempeño de Productos:**\n    *   **Líder en ventas:** Orden Boneless Buffalo (250g) con **20 unidades** vendidas.\n    * ', '2026-12-01 04:26:36'),
(75, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d | base 5d, ~3.2 ped/día): Ingreso esperado $26,450.46 (P10: $4,040.15 / P90: $48,039.57), Utilidad neta estimada $11,324.72.', '2026-12-01 04:27:01'),
(76, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993 (Correlación positiva muy fuerte (r = 0.999)); Descuentos vs Ventas r=0.9844.', '2026-12-01 04:27:06'),
(77, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos evaluada: 6 factores analizados; 0 críticos.', '2026-12-01 04:27:08'),
(78, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $26,487.46 (P10: $4,074.65 / P90: $47,919.60), Utilidad neta estimada $11,340.56. Recomendación: presupuestar gastos fijos sobre el piso seguro de $4,074.65 y surtir insumos para ~96 órdenes.', '2026-12-01 04:39:41'),
(79, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:40:21'),
(80, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos: 0 críticos, 4 altos. Revisa \'Cuello de botella en freidoras / tiempos de entrega\' antes del fin de semana para evitar que escale a nivel crítico.', '2026-12-01 04:40:28'),
(81, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:40:42'),
(82, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:40:44'),
(83, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:40:45'),
(84, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:40:46'),
(85, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Las promociones y cupones sí están empujando las ventas totales (r = 0.98). Mantén activas las promos en días flojos (martes a jueves) para elevar el tráfico sin sacrificar margen los fines de semana.', '2026-12-01 04:41:32'),
(86, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $26,500.28 (P10: $4,124.20 / P90: $48,126.07), Utilidad neta estimada $11,346.05. Recomendación: presupuestar gastos fijos sobre el piso seguro de $4,124.20 y surtir insumos para ~96 órdenes.', '2026-12-01 05:04:35'),
(87, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Los descuentos acompañan días de mayor venta (r = 0.984): úsalos de forma controlada en días tranquilos para mover volumen sin sacrificar el margen en horas pico.', '2026-12-01 05:04:39'),
(88, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos: 0 críticos, 4 altos. Atiende pronto: Cuello de botella en freidoras / tiempos de entrega. Tiempo promedio actual: 14.0 min. Pre-cocinar lotes en horas pico (viernes-domingo).', '2026-12-01 05:04:43'),
(89, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $26,357.10 (P10: $3,528.26 / P90: $47,708.54), Utilidad neta estimada $11,284.74. Recomendación: presupuestar gastos fijos sobre el piso seguro de $3,528.26 y surtir insumos para ~96 órdenes.', '2026-12-01 05:07:12'),
(90, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Los descuentos acompañan días de mayor venta (r = 0.984): úsalos de forma controlada en días tranquilos para mover volumen sin sacrificar el margen en horas pico.', '2026-12-01 05:07:18'),
(91, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos: 0 críticos, 4 altos. Atiende pronto: Cuello de botella en freidoras / tiempos de entrega. Tiempo promedio actual: 14.0 min. Pre-cocinar lotes en horas pico (viernes-domingo).', '2026-12-01 05:07:22'),
(92, 1, 'CHATBOT_IA', '{\"pregunta\": \"¿Cuál es el estado actual de ventas e inventario crítico?\"}', '**Informe Ejecutivo: Estado de Ventas e Inventario - Don Cheto Wings**\n\nDe acuerdo con los datos más recientes del Sistema de Apoyo a Decisiones (SAD), el estado actual es el siguiente:\n\n### 1. Desempeño de Ventas\n*   **Ingresos Totales:** $3,632.00 MXN.\n*   **Volumen de Operación:** 16 pedidos pagados.\n*   **Ticket Promedio:** $227.00 MXN.\n*   **Producto Estrella:** **Orden Boneless Buffalo (250g)** con 20 unidades vendidas, seguido por Refresco', '2026-12-01 05:07:32'),
(93, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $26,555.06 (P10: $4,558.52 / P90: $47,420.66), Utilidad neta estimada $11,369.50. Recomendación: presupuestar gastos fijos sobre el piso seguro de $4,558.52 y surtir insumos para ~96 órdenes.', '2026-12-01 05:10:36'),
(94, 1, 'MATRIZ_RIESGOS', '{}', 'Matriz de Riesgos: 0 críticos, 4 altos. Atiende pronto: Cuello de botella en freidoras / tiempos de entrega. Tiempo promedio actual: 14.0 min. Pre-cocinar lotes en horas pico (viernes-domingo).', '2026-12-01 15:58:11'),
(95, 1, 'PEARSON', '{\"muestras\": 10}', 'Pearson (Datos reales + serie histórica base): Pedidos vs Ventas r=0.9993; Descuentos vs Ventas r=0.9844. Los descuentos acompañan días de mayor venta (r = 0.984): úsalos de forma controlada en días tranquilos para mover volumen sin sacrificar el margen en horas pico.', '2026-12-01 15:58:43'),
(96, 1, 'MONTE_CARLO', '{\"iteraciones\": 10000, \"dias\": 30}', 'Monte Carlo (10000 iter, 30d): Ingreso esperado $26,368.30 (P10: $4,188.19 / P90: $47,651.60), Utilidad neta estimada $11,289.54. Recomendación: presupuestar gastos fijos sobre el piso seguro de $4,188.19 y surtir insumos para ~96 órdenes.', '2026-12-01 22:54:09');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `insumos`
--

CREATE TABLE `insumos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `unidad_medida` enum('KG','LITROS','PIEZAS','GRAMOS','ML') NOT NULL,
  `existencia_actual` decimal(10,2) NOT NULL DEFAULT 0.00,
  `stock_minimo` decimal(10,2) NOT NULL DEFAULT 5.00,
  `costo_unitario` decimal(10,2) NOT NULL DEFAULT 0.00,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `proveedor` varchar(120) DEFAULT 'Proveedor General'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `insumos`
--

INSERT INTO `insumos` (`id`, `nombre`, `unidad_medida`, `existencia_actual`, `stock_minimo`, `costo_unitario`, `activo`, `proveedor`) VALUES
(1, 'Alitas de Pollo Crudas', 'KG', 25.00, 8.00, 78.00, 1, 'Proveedor General'),
(2, 'Pechuga de Pollo (Boneless)', 'KG', 17.00, 6.00, 95.00, 1, 'Proveedor General'),
(3, 'Salsa BBQ', 'LITROS', 6.50, 2.00, 65.00, 1, 'Proveedor General'),
(4, 'Salsa Mango Habanero', 'LITROS', 5.00, 2.00, 85.00, 1, 'Proveedor General'),
(5, 'Aceite para Freír', 'LITROS', 21.80, 5.00, 42.00, 1, 'Proveedor General');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `movimientos_inventario`
--

CREATE TABLE `movimientos_inventario` (
  `id` int(11) NOT NULL,
  `insumo_id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `tipo` enum('ENTRADA_COMPRA','SALIDA_VENTA','MERMA','AJUSTE') NOT NULL,
  `cantidad` decimal(10,2) NOT NULL,
  `observacion` varchar(255) DEFAULT NULL,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `movimientos_inventario`
--

INSERT INTO `movimientos_inventario` (`id`, `insumo_id`, `usuario_id`, `tipo`, `cantidad`, `observacion`, `creado_en`) VALUES
(1, 5, 1, 'ENTRADA_COMPRA', 4.00, 'Abastecimiento de proveedor', '2026-12-01 03:22:47'),
(2, 4, 1, 'ENTRADA_COMPRA', 1.00, 'Abastecimiento de proveedor', '2026-12-01 03:25:13'),
(3, 2, 2, 'SALIDA_VENTA', 1.00, 'Pedido #15 (4x Orden Boneless Buffalo (250g))', '2026-12-01 04:23:24'),
(4, 5, 2, 'SALIDA_VENTA', 0.20, 'Pedido #15 (4x Orden Boneless Buffalo (250g))', '2026-12-01 04:23:24');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedidos`
--

CREATE TABLE `pedidos` (
  `id` int(11) NOT NULL,
  `cliente_id` int(11) DEFAULT NULL,
  `tipo_pedido` enum('MOSTRADOR','PARA_LLEVAR','ENTREGA') NOT NULL DEFAULT 'MOSTRADOR',
  `cajero_id` int(11) NOT NULL,
  `estado` enum('PENDIENTE','PREPARANDO','LISTO','ENTREGADO') NOT NULL DEFAULT 'PENDIENTE',
  `pagado` tinyint(1) NOT NULL DEFAULT 0,
  `metodo_pago` enum('EFECTIVO','TARJETA','TRANSFERENCIA') DEFAULT NULL,
  `total` decimal(12,2) NOT NULL DEFAULT 0.00,
  `descuento` decimal(10,2) NOT NULL DEFAULT 0.00,
  `recibido` decimal(12,2) DEFAULT NULL,
  `cambio` decimal(12,2) DEFAULT NULL,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp(),
  `pagado_en` datetime DEFAULT NULL,
  `inicio_preparacion` datetime DEFAULT NULL,
  `fin_preparacion` datetime DEFAULT NULL,
  `motivo_cancelacion` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `pedidos`
--

INSERT INTO `pedidos` (`id`, `cliente_id`, `tipo_pedido`, `cajero_id`, `estado`, `pagado`, `metodo_pago`, `total`, `descuento`, `recibido`, `cambio`, `creado_en`, `pagado_en`, `inicio_preparacion`, `fin_preparacion`, `motivo_cancelacion`) VALUES
(1, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 130.00, 0.00, 130.00, 0.00, '2026-11-24 21:19:08', '2026-11-24 15:28:19', '2026-11-24 15:23:21', '2026-11-24 15:23:28', NULL),
(2, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 65.00, 0.00, 65.00, 0.00, '2026-11-24 21:28:07', '2026-11-24 15:28:23', '2026-11-24 15:28:10', '2026-11-24 15:28:11', NULL),
(3, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 280.00, 0.00, 280.00, 0.00, '2026-11-25 00:16:18', '2026-11-24 18:17:01', '2026-11-24 18:16:44', '2026-11-24 18:16:51', NULL),
(4, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 65.00, 0.00, 65.00, 0.00, '2026-11-25 00:23:24', '2026-11-24 18:44:21', '2026-11-24 18:24:19', '2026-11-24 18:24:20', NULL),
(5, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 130.00, 0.00, 130.00, 0.00, '2026-11-25 16:45:53', '2026-11-25 11:00:59', '2026-11-25 10:46:01', '2026-11-25 10:46:03', NULL),
(6, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'TARJETA', 30.00, 0.00, 30.00, 0.00, '2026-11-25 17:00:55', '2026-11-25 11:01:09', '2026-11-25 11:01:27', '2026-11-25 11:01:28', NULL),
(7, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 650.00, 0.00, 700.00, 50.00, '2026-11-25 17:02:05', '2026-11-25 11:02:38', '2026-11-25 11:02:09', '2026-11-25 11:02:10', NULL),
(8, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 520.00, 0.00, 520.00, 0.00, '2026-11-25 23:46:40', '2026-11-25 17:46:45', '2026-11-25 17:46:52', '2026-11-25 17:46:53', NULL),
(9, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'TRANSFERENCIA', 405.00, 0.00, 405.00, 0.00, '2026-11-25 23:52:03', '2026-11-25 17:52:31', '2026-11-25 17:52:16', '2026-11-25 17:52:19', NULL),
(10, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'TRANSFERENCIA', 130.00, 0.00, 130.00, 0.00, '2026-11-26 00:50:57', '2026-11-30 21:08:25', '2026-11-25 18:52:03', '2026-11-25 18:52:04', NULL),
(11, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 140.00, 0.00, 140.00, 0.00, '2026-11-26 03:44:08', '2026-11-30 21:08:20', '2026-11-30 21:10:45', '2026-11-30 21:10:46', NULL),
(12, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 520.00, 0.00, 600.00, 80.00, '2026-11-26 03:45:12', '2026-11-26 19:09:07', '2026-11-30 21:10:45', '2026-11-30 21:10:47', NULL),
(13, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 30.00, 0.00, 30.00, 0.00, '2026-12-01 03:10:20', '2026-11-30 21:10:24', '2026-11-30 21:10:44', '2026-11-30 21:10:48', NULL),
(14, NULL, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'EFECTIVO', 30.00, 0.00, 30.00, 0.00, '2026-12-01 03:21:43', '2026-11-30 21:21:46', '2026-12-01 03:26:01', '2026-12-01 03:26:02', NULL),
(15, 1, 'MOSTRADOR', 2, 'ENTREGADO', 1, 'TARJETA', 442.00, 78.00, 442.00, 0.00, '2026-12-01 04:23:24', '2026-12-01 04:23:29', '2026-12-01 04:24:21', '2026-12-01 04:24:21', NULL),
(16, NULL, 'MOSTRADOR', 2, 'PENDIENTE', 1, 'EFECTIVO', 65.00, 0.00, 65.00, 0.00, '2026-12-01 04:26:14', '2026-12-01 04:26:17', NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedido_detalles`
--

CREATE TABLE `pedido_detalles` (
  `id` int(11) NOT NULL,
  `pedido_id` int(11) NOT NULL,
  `producto_id` int(11) NOT NULL,
  `cantidad` int(11) NOT NULL,
  `precio_unitario` decimal(10,2) NOT NULL,
  `subtotal` decimal(12,2) NOT NULL
) ;

--
-- Volcado de datos para la tabla `pedido_detalles`
--

INSERT INTO `pedido_detalles` (`id`, `pedido_id`, `producto_id`, `cantidad`, `precio_unitario`, `subtotal`) VALUES
(1, 1, 4, 2, 65.00, 130.00),
(2, 2, 4, 1, 65.00, 65.00),
(3, 3, 3, 1, 130.00, 130.00),
(4, 3, 5, 5, 30.00, 150.00),
(5, 4, 4, 1, 65.00, 65.00),
(6, 5, 3, 1, 130.00, 130.00),
(7, 6, 5, 1, 30.00, 30.00),
(8, 7, 3, 5, 130.00, 650.00),
(9, 8, 3, 4, 130.00, 520.00),
(10, 9, 1, 3, 135.00, 405.00),
(11, 10, 3, 1, 130.00, 130.00),
(12, 11, 2, 1, 140.00, 140.00),
(13, 12, 3, 4, 130.00, 520.00),
(14, 13, 5, 1, 30.00, 30.00),
(15, 14, 5, 1, 30.00, 30.00),
(16, 15, 3, 4, 130.00, 520.00),
(17, 16, 4, 1, 65.00, 65.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `productos`
--

CREATE TABLE `productos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(120) NOT NULL,
  `categoria` varchar(70) NOT NULL DEFAULT 'General',
  `precio` decimal(10,2) NOT NULL,
  `costo_estimado` decimal(10,2) NOT NULL DEFAULT 0.00,
  `stock` int(11) NOT NULL DEFAULT 0,
  `activo` tinyint(1) NOT NULL DEFAULT 1
) ;

--
-- Volcado de datos para la tabla `productos`
--

INSERT INTO `productos` (`id`, `nombre`, `categoria`, `precio`, `costo_estimado`, `stock`, `activo`) VALUES
(1, 'Orden 10 Alitas BBQ', 'Alitas', 135.00, 58.00, 47, 1),
(2, 'Orden 10 Alitas Mango Habanero', 'Alitas', 140.00, 62.00, 44, 1),
(3, 'Orden Boneless Buffalo (250g)', 'Boneless', 130.00, 55.00, 20, 1),
(4, 'Papas Gajo Sazonadas', 'Complementos', 65.00, 22.00, 55, 1),
(5, 'Refresco 600ml', 'Bebidas', 30.00, 14.00, 92, 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `promociones`
--

CREATE TABLE `promociones` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `codigo` varchar(30) DEFAULT NULL,
  `porcentaje_descuento` decimal(5,2) NOT NULL,
  `activa` tinyint(1) NOT NULL DEFAULT 1,
  `fecha_inicio` date DEFAULT NULL,
  `fecha_fin` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `promociones`
--

INSERT INTO `promociones` (`id`, `nombre`, `codigo`, `porcentaje_descuento`, `activa`, `fecha_inicio`, `fecha_fin`) VALUES
(1, 'Jueves de Alitas 10%', 'CHETO10', 10.00, 1, NULL, NULL),
(2, 'Cliente Frecuente 15%', 'VIP15', 15.00, 1, NULL, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `recetas`
--

CREATE TABLE `recetas` (
  `id` int(11) NOT NULL,
  `producto_id` int(11) NOT NULL,
  `insumo_id` int(11) NOT NULL,
  `cantidad_requerida` decimal(10,3) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `recetas`
--

INSERT INTO `recetas` (`id`, `producto_id`, `insumo_id`, `cantidad_requerida`) VALUES
(1, 1, 1, 0.450),
(2, 1, 3, 0.080),
(3, 1, 5, 0.050),
(4, 2, 1, 0.450),
(5, 2, 4, 0.080),
(6, 2, 5, 0.050),
(7, 3, 2, 0.250),
(8, 3, 5, 0.050);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `usuario` varchar(60) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `rol` varchar(20) NOT NULL DEFAULT 'CAJERO',
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `creado_en` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `nombre`, `usuario`, `password_hash`, `rol`, `activo`, `creado_en`) VALUES
(1, 'Administrador Don Cheto', 'admin', '$2b$12$GETSmPjVazDClgHH78XNmu0a9DjfQU5eyF1AIyyD0/cod1oIm7eMi', 'ADMIN', 1, '2026-11-24 17:23:22'),
(2, 'Empleado Caja y Cocina', 'empleado', '$2b$12$PSuJ/UKmyh30keoRXyhoiO/ERm6Z5l2JiXeRZuPMPvyBja9939EKu', 'EMPLEADO', 1, '2026-11-24 17:23:22'),
(5, 'dulce', 'dulce', '$2b$12$PDDYcE3FC6QgFkKegk5bk.F3/oL.ppuFd9d.Ke04ALxnDZX.n69iy', 'COCINERO', 1, '2026-11-26 00:51:55'),
(6, 'marco salas', 'salas', '$2b$12$P7rcHZhPlrXpGAr8fvVhoux/.PrkauYajOThd9NgsT62QfEvmdql6', 'CAJERO', 1, '2026-12-01 04:22:27');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `bitacora_auditoria`
--
ALTER TABLE `bitacora_auditoria`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `historial_sad`
--
ALTER TABLE `historial_sad`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `insumos`
--
ALTER TABLE `insumos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `movimientos_inventario`
--
ALTER TABLE `movimientos_inventario`
  ADD PRIMARY KEY (`id`),
  ADD KEY `insumo_id` (`insumo_id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cliente_id` (`cliente_id`),
  ADD KEY `cajero_id` (`cajero_id`);

--
-- Indices de la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  ADD PRIMARY KEY (`id`),
  ADD KEY `pedido_id` (`pedido_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- Indices de la tabla `productos`
--
ALTER TABLE `productos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `promociones`
--
ALTER TABLE `promociones`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `codigo` (`codigo`);

--
-- Indices de la tabla `recetas`
--
ALTER TABLE `recetas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `producto_id` (`producto_id`),
  ADD KEY `insumo_id` (`insumo_id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `usuario` (`usuario`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `bitacora_auditoria`
--
ALTER TABLE `bitacora_auditoria`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=59;

--
-- AUTO_INCREMENT de la tabla `clientes`
--
ALTER TABLE `clientes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `historial_sad`
--
ALTER TABLE `historial_sad`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=97;

--
-- AUTO_INCREMENT de la tabla `insumos`
--
ALTER TABLE `insumos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `movimientos_inventario`
--
ALTER TABLE `movimientos_inventario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT de la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `productos`
--
ALTER TABLE `productos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `promociones`
--
ALTER TABLE `promociones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `recetas`
--
ALTER TABLE `recetas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `bitacora_auditoria`
--
ALTER TABLE `bitacora_auditoria`
  ADD CONSTRAINT `bitacora_auditoria_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `historial_sad`
--
ALTER TABLE `historial_sad`
  ADD CONSTRAINT `historial_sad_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `movimientos_inventario`
--
ALTER TABLE `movimientos_inventario`
  ADD CONSTRAINT `movimientos_inventario_ibfk_1` FOREIGN KEY (`insumo_id`) REFERENCES `insumos` (`id`),
  ADD CONSTRAINT `movimientos_inventario_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD CONSTRAINT `pedidos_ibfk_1` FOREIGN KEY (`cliente_id`) REFERENCES `clientes` (`id`) ON DELETE SET NULL,
  ADD CONSTRAINT `pedidos_ibfk_2` FOREIGN KEY (`cajero_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  ADD CONSTRAINT `pedido_detalles_ibfk_1` FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`),
  ADD CONSTRAINT `pedido_detalles_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`);

--
-- Filtros para la tabla `recetas`
--
ALTER TABLE `recetas`
  ADD CONSTRAINT `recetas_ibfk_1` FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `recetas_ibfk_2` FOREIGN KEY (`insumo_id`) REFERENCES `insumos` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
