-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 16-12-2026 a las 14:23:21
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `mype360`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cierre`
--

CREATE TABLE `cierre` (
  `id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `apertura` decimal(10,2) DEFAULT NULL,
  `entradas` decimal(10,2) DEFAULT NULL,
  `salidas` decimal(10,2) DEFAULT NULL,
  `esperado` decimal(10,2) DEFAULT NULL,
  `contado` decimal(10,2) DEFAULT NULL,
  `diferencia` decimal(10,2) DEFAULT NULL,
  `responsable` varchar(80) DEFAULT NULL,
  `obs` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `cierre`
--

INSERT INTO `cierre` (`id`, `fecha`, `apertura`, `entradas`, `salidas`, `esperado`, `contado`, `diferencia`, `responsable`, `obs`) VALUES
(1, '2026-12-12 20:37:22', 0.00, 195.09, 10.50, 184.59, 184.59, 0.00, 'alexander coaquira', '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cliente`
--

CREATE TABLE `cliente` (
  `id` int(11) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `doc` varchar(15) DEFAULT NULL,
  `telefono` varchar(30) DEFAULT NULL,
  `desc_pct` decimal(5,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `cliente`
--

INSERT INTO `cliente` (`id`, `nombre`, `doc`, `telefono`, `desc_pct`) VALUES
(1, 'Tienda Rosita', '10123456789', '', 0.00),
(2, 'plazita', '987654321', '888888888', 0.00),
(3, 'lucho', '', '222222222', 0.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `compra`
--

CREATE TABLE `compra` (
  `id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `proveedor_id` int(11) NOT NULL,
  `documento` varchar(40) DEFAULT NULL,
  `condicion` varchar(10) DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `vence` date DEFAULT NULL,
  `anulada` tinyint(1) DEFAULT NULL,
  `motivo_anul` varchar(200) DEFAULT NULL,
  `usuario` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `compra`
--

INSERT INTO `compra` (`id`, `fecha`, `proveedor_id`, `documento`, `condicion`, `total`, `vence`, `anulada`, `motivo_anul`, `usuario`) VALUES
(1, '2026-12-12 20:30:57', 1, '555555555', 'Contado', 10.50, NULL, 0, NULL, 'alexander coaquira');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `compra_item`
--

CREATE TABLE `compra_item` (
  `id` int(11) NOT NULL,
  `compra_id` int(11) NOT NULL,
  `producto_id` int(11) DEFAULT NULL,
  `nombre` varchar(150) DEFAULT NULL,
  `cantidad` int(11) DEFAULT NULL,
  `costo` decimal(10,2) DEFAULT NULL,
  `importe` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `compra_item`
--

INSERT INTO `compra_item` (`id`, `compra_id`, `producto_id`, `nombre`, `cantidad`, `costo`, `importe`) VALUES
(1, 1, 3, 'Leche Gloria 400g', 3, 3.50, 10.50);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `config`
--

CREATE TABLE `config` (
  `k` varchar(40) NOT NULL,
  `v` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `config`
--

INSERT INTO `config` (`k`, `v`) VALUES
('apertura', '184.59');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `mov_caja`
--

CREATE TABLE `mov_caja` (
  `id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `tipo` varchar(3) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `motivo` varchar(200) DEFAULT NULL,
  `pago_id` int(11) DEFAULT NULL,
  `anulado` tinyint(1) DEFAULT NULL,
  `cierre_id` int(11) DEFAULT NULL,
  `usuario` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `mov_caja`
--

INSERT INTO `mov_caja` (`id`, `fecha`, `tipo`, `monto`, `motivo`, `pago_id`, `anulado`, `cierre_id`, `usuario`) VALUES
(1, '2026-12-07 08:20:24', 'in', 31.00, 'Nota de venta NV01-00000001', 2, 0, 1, NULL),
(2, '2026-12-07 09:58:41', 'in', 8.50, 'Boleta B001-00000002', 3, 0, 1, NULL),
(3, '2026-12-12 15:25:49', 'in', 99.60, 'Boleta B001-00000004', 5, 0, 1, 'alexander coaquira'),
(4, '2026-12-12 19:55:48', 'in', 45.00, 'Boleta B001-00000005', 6, 0, 1, 'alexander coaquira'),
(5, '2026-12-12 19:59:38', 'in', 4.00, 'Boleta B001-00000006', 7, 0, 1, 'alexander coaquira'),
(6, '2026-12-12 20:01:04', 'in', 4.00, 'Factura F001-00000001', 8, 0, 1, 'alexander coaquira'),
(7, '2026-12-12 20:04:34', 'in', 2.99, 'Boleta B001-00000006', 10, 0, 1, 'alexander coaquira'),
(8, '2026-12-12 20:30:57', 'out', 10.50, 'Pago a ayudin (compra #1)', NULL, 0, 1, 'alexander coaquira'),
(9, '2026-12-12 22:17:49', 'in', 8.50, 'Nota de venta NV01-00000002', 11, 0, NULL, 'alexander coaquira'),
(10, '2026-12-12 22:29:15', 'in', 8.50, 'Nota de venta NV01-00000003', 12, 0, NULL, 'alexander coaquira'),
(11, '2026-12-13 11:53:34', 'in', 336.00, 'Nota de venta NV01-00000004', 13, 0, NULL, 'alexander coaquira'),
(12, '2026-12-13 11:58:54', 'in', 5.50, 'Factura F001-00000002', 14, 1, NULL, 'alexander coaquira'),
(13, '2026-12-14 10:32:32', 'in', 8.50, 'Boleta B001-00000007', 15, 0, NULL, 'alexander coaquira'),
(14, '2026-12-14 11:00:25', 'in', 8.50, 'Boleta B001-00000008', 16, 0, NULL, 'alexander coaquira');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pago`
--

CREATE TABLE `pago` (
  `id` int(11) NOT NULL,
  `venta_id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `metodo` varchar(20) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `referencia` varchar(60) DEFAULT NULL,
  `nota` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `pago`
--

INSERT INTO `pago` (`id`, `venta_id`, `fecha`, `metodo`, `monto`, `referencia`, `nota`) VALUES
(1, 1, '2026-12-07 08:19:15', 'Yape', 8.50, '123456789', ''),
(2, 2, '2026-12-07 08:20:24', 'Efectivo', 31.00, '', ''),
(3, 3, '2026-12-07 09:58:41', 'Efectivo', 8.50, '', ''),
(4, 4, '2026-12-12 15:18:46', 'Yape', 49.80, '119922333', ''),
(5, 5, '2026-12-12 15:25:49', 'Efectivo', 99.60, '', ''),
(6, 6, '2026-12-12 19:55:48', 'Efectivo', 45.00, '', ''),
(7, 7, '2026-12-12 19:59:38', 'Efectivo', 4.00, '', 'Abono inicial'),
(8, 8, '2026-12-12 20:01:04', 'Efectivo', 4.00, '', ''),
(9, 8, '2026-12-12 20:01:04', 'Yape', 4.50, '121212121', ''),
(10, 7, '2026-12-12 20:04:34', 'Efectivo', 2.99, '', 'Abono'),
(11, 9, '2026-12-12 22:17:49', 'Efectivo', 8.50, '', ''),
(12, 10, '2026-12-12 22:29:15', 'Efectivo', 8.50, '', ''),
(13, 11, '2026-12-13 11:53:34', 'Efectivo', 336.00, '', ''),
(14, 12, '2026-12-13 11:58:54', 'Efectivo', 5.50, '', ''),
(15, 13, '2026-12-14 10:32:32', 'Efectivo', 8.50, '', ''),
(16, 14, '2026-12-14 11:00:25', 'Efectivo', 8.50, '', '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pago_compra`
--

CREATE TABLE `pago_compra` (
  `id` int(11) NOT NULL,
  `compra_id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `metodo` varchar(20) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `referencia` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `pago_compra`
--

INSERT INTO `pago_compra` (`id`, `compra_id`, `fecha`, `metodo`, `monto`, `referencia`) VALUES
(1, 1, '2026-12-12 20:30:57', 'Efectivo', 10.50, '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto`
--

CREATE TABLE `producto` (
  `id` int(11) NOT NULL,
  `codigo` varchar(40) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `categoria` varchar(60) DEFAULT NULL,
  `marca` varchar(60) DEFAULT NULL,
  `ubicacion` varchar(60) DEFAULT NULL,
  `precio` decimal(10,2) DEFAULT NULL,
  `precio_mayor` decimal(10,2) DEFAULT NULL,
  `precio_bulto` decimal(10,2) DEFAULT NULL,
  `q_mayor` int(11) DEFAULT NULL,
  `q_bulto` int(11) DEFAULT NULL,
  `costo` decimal(10,2) DEFAULT NULL,
  `stock` int(11) DEFAULT NULL,
  `stock_min` int(11) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `producto`
--

INSERT INTO `producto` (`id`, `codigo`, `nombre`, `categoria`, `marca`, `ubicacion`, `precio`, `precio_mayor`, `precio_bulto`, `q_mayor`, `q_bulto`, `costo`, `stock`, `stock_min`, `activo`) VALUES
(1, '7751001', 'Arroz Costeño 5kg', 'General', '', '', 31.00, 29.50, 28.00, 6, 12, 25.50, 43, 20, 1),
(2, '7751002', 'Aceite Primor 1L', 'General', '', '', 8.50, 7.80, 7.50, 6, 12, 6.40, 48, 20, 1),
(3, '7751003', 'Leche Gloria 400g', 'General', '', '', 4.80, 4.40, 4.20, 6, 12, 3.50, 144, 20, 1),
(4, '7751004', 'Atún Florida 170g', 'General', '', '', 5.50, 5.00, 4.70, 6, 12, 3.90, 30, 20, 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `proveedor`
--

CREATE TABLE `proveedor` (
  `id` int(11) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `ruc` varchar(15) DEFAULT NULL,
  `telefono` varchar(30) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `proveedor`
--

INSERT INTO `proveedor` (`id`, `nombre`, `ruc`, `telefono`) VALUES
(1, 'ayudin', '777777777', '66666666');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `serie`
--

CREATE TABLE `serie` (
  `codigo` varchar(6) NOT NULL,
  `tipo` varchar(20) DEFAULT NULL,
  `correlativo` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `serie`
--

INSERT INTO `serie` (`codigo`, `tipo`, `correlativo`) VALUES
('B001', 'Boleta', 8),
('F001', 'Factura', 2),
('NV01', 'Nota de venta', 4);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

CREATE TABLE `usuario` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `usuario` varchar(30) NOT NULL,
  `clave_hash` varchar(255) NOT NULL,
  `rol` varchar(10) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `creado` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `usuario`
--

INSERT INTO `usuario` (`id`, `nombre`, `usuario`, `clave_hash`, `rol`, `activo`, `creado`) VALUES
(1, 'alexander coaquira', 'ale2027', 'scrypt:32768:8:1$yjDsJg5OA8IA0WQ5$10c58de240ab31e71d9895e2f26bc78182a641313ae0f026adba94fcabda805316176e7c0862fc0f415627bf325c0a3677493d0a1a43ab40c8e0dd701aacb226', 'Dueño', 1, '2026-12-12 15:17:43'),
(2, 'juan', 'juan123', 'scrypt:32768:8:1$J5kEG6YX161Ge1oe$18c4b80ff759e1bb86403030dfd719d1915d541e976993b6cd9bb6dea198398b7ba13e0b2642915559838c511e8947050fa20c5078a1c6975a07f84afc60ce1a', 'Vendedor', 1, '2026-12-12 22:15:03'),
(3, 'katy', 'katy123', 'scrypt:32768:8:1$JAenOxakQoovsWxY$b78e39ff49e7aa5e81504102600ff176a1bcb398a05b79a109583cd202ccdff1a7a1708b726884f3d3ce128bf7bb1ec723c36c7aff268e334e76ae2e4b8711b5', 'Vendedor', 1, '2026-12-14 09:46:44');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `venta`
--

CREATE TABLE `venta` (
  `id` int(11) NOT NULL,
  `fecha` datetime DEFAULT NULL,
  `cliente_id` int(11) DEFAULT NULL,
  `comprobante` varchar(20) DEFAULT NULL,
  `serie` varchar(6) DEFAULT NULL,
  `numero` int(11) DEFAULT NULL,
  `condicion` varchar(10) DEFAULT NULL,
  `subtotal` decimal(10,2) DEFAULT NULL,
  `descuento` decimal(10,2) DEFAULT NULL,
  `igv` decimal(10,2) DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `vence` date DEFAULT NULL,
  `anulada` tinyint(1) DEFAULT NULL,
  `motivo_anul` varchar(200) DEFAULT NULL,
  `usuario` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `venta`
--

INSERT INTO `venta` (`id`, `fecha`, `cliente_id`, `comprobante`, `serie`, `numero`, `condicion`, `subtotal`, `descuento`, `igv`, `total`, `vence`, `anulada`, `motivo_anul`, `usuario`) VALUES
(1, '2026-12-07 08:19:15', NULL, 'Boleta', 'B001', 1, 'Contado', 7.20, 0.00, 1.30, 8.50, NULL, 0, NULL, NULL),
(2, '2026-12-07 08:20:24', 1, 'Nota de venta', 'NV01', 1, 'Contado', 31.00, 0.00, 0.00, 31.00, NULL, 0, NULL, NULL),
(3, '2026-12-07 09:58:41', 1, 'Boleta', 'B001', 2, 'Contado', 7.20, 0.00, 1.30, 8.50, NULL, 0, NULL, NULL),
(4, '2026-12-12 15:18:46', 1, 'Boleta', 'B001', 3, 'Contado', 42.20, 0.00, 7.60, 49.80, NULL, 0, NULL, 'alexander coaquira'),
(5, '2026-12-12 15:25:49', 2, 'Boleta', 'B001', 4, 'Contado', 84.41, 0.00, 15.19, 99.60, NULL, 0, NULL, 'alexander coaquira'),
(6, '2026-12-12 19:55:48', 1, 'Boleta', 'B001', 5, 'Contado', 38.14, 0.00, 6.86, 45.00, NULL, 0, NULL, 'alexander coaquira'),
(7, '2026-12-12 19:59:38', 2, 'Boleta', 'B001', 6, 'Fiado', 7.20, 0.00, 1.30, 8.50, '2026-12-27', 0, NULL, 'alexander coaquira'),
(8, '2026-12-12 20:01:04', 1, 'Factura', 'F001', 1, 'Contado', 7.20, 0.00, 1.30, 8.50, NULL, 0, NULL, 'alexander coaquira'),
(9, '2026-12-12 22:17:49', 2, 'Nota de venta', 'NV01', 2, 'Contado', 8.50, 0.00, 0.00, 8.50, NULL, 0, NULL, 'alexander coaquira'),
(10, '2026-12-12 22:29:15', 3, 'Nota de venta', 'NV01', 3, 'Contado', 8.50, 0.00, 0.00, 8.50, NULL, 0, NULL, 'alexander coaquira'),
(11, '2026-12-13 11:53:34', 2, 'Nota de venta', 'NV01', 4, 'Contado', 336.00, 0.00, 0.00, 336.00, NULL, 0, NULL, 'alexander coaquira'),
(12, '2026-12-13 11:58:54', 1, 'Factura', 'F001', 2, 'Contado', 4.66, 0.00, 0.84, 5.50, NULL, 1, 'falta de dinero', 'alexander coaquira'),
(13, '2026-12-14 10:32:32', 1, 'Boleta', 'B001', 7, 'Contado', 7.20, 0.00, 1.30, 8.50, NULL, 0, NULL, 'alexander coaquira'),
(14, '2026-12-14 11:00:25', 1, 'Boleta', 'B001', 8, 'Contado', 7.20, 0.00, 1.30, 8.50, NULL, 0, NULL, 'alexander coaquira');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `venta_item`
--

CREATE TABLE `venta_item` (
  `id` int(11) NOT NULL,
  `venta_id` int(11) NOT NULL,
  `producto_id` int(11) DEFAULT NULL,
  `nombre` varchar(150) DEFAULT NULL,
  `cantidad` int(11) DEFAULT NULL,
  `precio` decimal(10,2) DEFAULT NULL,
  `importe` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `venta_item`
--

INSERT INTO `venta_item` (`id`, `venta_id`, `producto_id`, `nombre`, `cantidad`, `precio`, `importe`) VALUES
(1, 1, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(2, 2, 1, 'Arroz Costeño 5kg', 1, 31.00, 31.00),
(3, 3, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(4, 4, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(5, 4, 1, 'Arroz Costeño 5kg', 1, 31.00, 31.00),
(6, 4, 4, 'Atún Florida 170g', 1, 5.50, 5.50),
(7, 4, 3, 'Leche Gloria 400g', 1, 4.80, 4.80),
(8, 5, 2, 'Aceite Primor 1L', 2, 8.50, 17.00),
(9, 5, 1, 'Arroz Costeño 5kg', 2, 31.00, 62.00),
(10, 5, 4, 'Atún Florida 170g', 2, 5.50, 11.00),
(11, 5, 3, 'Leche Gloria 400g', 2, 4.80, 9.60),
(12, 6, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(13, 6, 1, 'Arroz Costeño 5kg', 1, 31.00, 31.00),
(14, 6, 4, 'Atún Florida 170g', 1, 5.50, 5.50),
(15, 7, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(16, 8, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(17, 9, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(18, 10, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(19, 11, 1, 'Arroz Costeño 5kg', 12, 28.00, 336.00),
(20, 12, 4, 'Atún Florida 170g', 1, 5.50, 5.50),
(21, 13, 2, 'Aceite Primor 1L', 1, 8.50, 8.50),
(22, 14, 2, 'Aceite Primor 1L', 1, 8.50, 8.50);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `cierre`
--
ALTER TABLE `cierre`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `cliente`
--
ALTER TABLE `cliente`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `compra`
--
ALTER TABLE `compra`
  ADD PRIMARY KEY (`id`),
  ADD KEY `proveedor_id` (`proveedor_id`),
  ADD KEY `ix_compra_fecha` (`fecha`);

--
-- Indices de la tabla `compra_item`
--
ALTER TABLE `compra_item`
  ADD PRIMARY KEY (`id`),
  ADD KEY `compra_id` (`compra_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- Indices de la tabla `config`
--
ALTER TABLE `config`
  ADD PRIMARY KEY (`k`);

--
-- Indices de la tabla `mov_caja`
--
ALTER TABLE `mov_caja`
  ADD PRIMARY KEY (`id`),
  ADD KEY `pago_id` (`pago_id`),
  ADD KEY `cierre_id` (`cierre_id`);

--
-- Indices de la tabla `pago`
--
ALTER TABLE `pago`
  ADD PRIMARY KEY (`id`),
  ADD KEY `venta_id` (`venta_id`);

--
-- Indices de la tabla `pago_compra`
--
ALTER TABLE `pago_compra`
  ADD PRIMARY KEY (`id`),
  ADD KEY `compra_id` (`compra_id`);

--
-- Indices de la tabla `producto`
--
ALTER TABLE `producto`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `codigo` (`codigo`);

--
-- Indices de la tabla `proveedor`
--
ALTER TABLE `proveedor`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `serie`
--
ALTER TABLE `serie`
  ADD PRIMARY KEY (`codigo`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `usuario` (`usuario`);

--
-- Indices de la tabla `venta`
--
ALTER TABLE `venta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cliente_id` (`cliente_id`),
  ADD KEY `ix_venta_fecha` (`fecha`);

--
-- Indices de la tabla `venta_item`
--
ALTER TABLE `venta_item`
  ADD PRIMARY KEY (`id`),
  ADD KEY `venta_id` (`venta_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `cierre`
--
ALTER TABLE `cierre`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `cliente`
--
ALTER TABLE `cliente`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `compra`
--
ALTER TABLE `compra`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `compra_item`
--
ALTER TABLE `compra_item`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `mov_caja`
--
ALTER TABLE `mov_caja`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT de la tabla `pago`
--
ALTER TABLE `pago`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT de la tabla `pago_compra`
--
ALTER TABLE `pago_compra`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `producto`
--
ALTER TABLE `producto`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `proveedor`
--
ALTER TABLE `proveedor`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `venta`
--
ALTER TABLE `venta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT de la tabla `venta_item`
--
ALTER TABLE `venta_item`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `compra`
--
ALTER TABLE `compra`
  ADD CONSTRAINT `compra_ibfk_1` FOREIGN KEY (`proveedor_id`) REFERENCES `proveedor` (`id`);

--
-- Filtros para la tabla `compra_item`
--
ALTER TABLE `compra_item`
  ADD CONSTRAINT `compra_item_ibfk_1` FOREIGN KEY (`compra_id`) REFERENCES `compra` (`id`),
  ADD CONSTRAINT `compra_item_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id`);

--
-- Filtros para la tabla `mov_caja`
--
ALTER TABLE `mov_caja`
  ADD CONSTRAINT `mov_caja_ibfk_1` FOREIGN KEY (`pago_id`) REFERENCES `pago` (`id`),
  ADD CONSTRAINT `mov_caja_ibfk_2` FOREIGN KEY (`cierre_id`) REFERENCES `cierre` (`id`);

--
-- Filtros para la tabla `pago`
--
ALTER TABLE `pago`
  ADD CONSTRAINT `pago_ibfk_1` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id`);

--
-- Filtros para la tabla `pago_compra`
--
ALTER TABLE `pago_compra`
  ADD CONSTRAINT `pago_compra_ibfk_1` FOREIGN KEY (`compra_id`) REFERENCES `compra` (`id`);

--
-- Filtros para la tabla `venta`
--
ALTER TABLE `venta`
  ADD CONSTRAINT `venta_ibfk_1` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`id`);

--
-- Filtros para la tabla `venta_item`
--
ALTER TABLE `venta_item`
  ADD CONSTRAINT `venta_item_ibfk_1` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id`),
  ADD CONSTRAINT `venta_item_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
