-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Dec 03, 2026 at 02:12 AM
-- Server version: 10.4.28-MariaDB
-- PHP Version: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `inventory_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `items`
--

CREATE TABLE `items` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `sku` varchar(40) NOT NULL,
  `name` varchar(140) NOT NULL,
  `category` varchar(80) NOT NULL DEFAULT 'General',
  `supplier_id` int(11) DEFAULT NULL,
  `quantity` int(11) NOT NULL DEFAULT 0,
  `reorder_level` int(11) NOT NULL DEFAULT 10,
  `unit_cost` decimal(10,2) NOT NULL DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `items`
--

INSERT INTO `items` (`id`, `user_id`, `sku`, `name`, `category`, `supplier_id`, `quantity`, `reorder_level`, `unit_cost`) VALUES
(1, 1, 'SKU-1001', 'Heavy-Duty Plastic Crates', 'Packaging', 2, 17, 25, 240.00),
(2, 1, 'SKU-1002', 'Organic Fertilizer (50kg)', 'Agriculture', 1, 6, 15, 1150.00),
(3, 1, 'SKU-1003', 'Thermal Shipping Liners', 'Cold Chain', 2, 42, 20, 90.00),
(4, 1, 'SKU-1004', 'Digital Weighing Scale', 'Equipment', 3, 10, 5, 1890.00),
(5, 1, 'SKU-1005', 'Barcode Sticker Rolls', 'Office', 3, 9, 10, 110.00),
(6, 2, 'SKU-101', 'Sweet Corn', 'Local', 5, 400, 10, 20.00),
(7, 2, 'SKU-120', 'Laptup Acer', 'General', 4, 20, 25, 30000.00),
(8, 2, 'SKU-167', 'Potato', 'Local', 6, 10, 10, 10.00);

-- --------------------------------------------------------

--
-- Table structure for table `restock_logs`
--

CREATE TABLE `restock_logs` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `item_id` int(11) NOT NULL,
  `action_type` enum('RESTOCK','STOCK_OUT') NOT NULL DEFAULT 'RESTOCK',
  `qty_change` int(11) NOT NULL,
  `unit_cost` decimal(10,2) NOT NULL DEFAULT 0.00,
  `notes` varchar(255) DEFAULT '',
  `logged_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `restock_logs`
--

INSERT INTO `restock_logs` (`id`, `user_id`, `item_id`, `action_type`, `qty_change`, `unit_cost`, `notes`, `logged_at`) VALUES
(1, 1, 1, 'RESTOCK', 18, 240.00, 'Initial warehouse stock', '2026-12-03 00:26:57'),
(2, 1, 2, 'RESTOCK', 6, 1150.00, 'Initial seasonal batch', '2026-12-03 00:26:57'),
(3, 1, 3, 'RESTOCK', 42, 85.00, 'Cold-chain prep delivery', '2026-12-03 00:26:57'),
(4, 1, 4, 'RESTOCK', 6, 1890.00, '', '2026-12-03 00:44:49'),
(5, 1, 1, 'STOCK_OUT', 1, 85.00, '', '2026-12-03 00:45:46'),
(6, 1, 5, 'STOCK_OUT', 4, 110.00, '', '2026-12-03 00:48:04'),
(7, 1, 5, 'STOCK_OUT', 5, 110.00, 'Halin kaau', '2026-12-03 00:52:59'),
(8, 1, 5, 'STOCK_OUT', 2, 110.00, 'fs', '2026-12-03 00:53:28'),
(9, 1, 5, 'STOCK_OUT', 10, 110.00, 'halin kaau sya', '2026-12-03 00:53:58'),
(10, 2, 6, 'RESTOCK', 400, 20.00, 'Opening stock', '2026-12-03 01:01:07'),
(11, 2, 7, 'RESTOCK', 20, 30000.00, 'Opening stock', '2026-12-03 01:02:14'),
(12, 2, 8, 'RESTOCK', 200, 10.00, 'Opening stock', '2026-12-03 01:03:09'),
(13, 2, 8, 'STOCK_OUT', 190, 10.00, 'daghan namalit', '2026-12-03 01:04:01');

-- --------------------------------------------------------

--
-- Table structure for table `suppliers`
--

CREATE TABLE `suppliers` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `name` varchar(120) NOT NULL,
  `contact_person` varchar(100) DEFAULT '',
  `phone` varchar(40) DEFAULT '',
  `email` varchar(150) DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `suppliers`
--

INSERT INTO `suppliers` (`id`, `user_id`, `name`, `contact_person`, `phone`, `email`) VALUES
(1, 1, 'Northern Mindanao Agro Supply', 'Elena Cruz', '0917-410-2201', 'sales@nmagro.ph'),
(2, 1, 'Metro Cold Packaging Co.', 'Marco Reyes', '0917-410-2202', 'orders@metropack.ph'),
(3, 1, 'Pacific Office & Hardware', 'Dina Santos', '0917-410-2203', 'supply@pacifichw.ph'),
(4, 2, 'Bics_tech', 'Aj Bicoy', '0987567677', 'bicoy@gmail.com'),
(5, 2, 'Aron_corn_hub', 'Aron Arcayan', '09768453695', 'Aron96@gmail.com'),
(6, 2, 'pinc_tato', 'Prince Caangay', '093546767767', 'Potatoprince@gmail.com');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(80) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password_hash`, `created_at`) VALUES
(1, 'admin', 'f7e26a31395d162eb0750c7818d0c66e$526a0eec13d7fdc4ac9e31871e0559c06361a467744008798ff56b81db54bcf0', '2026-12-03 00:26:57'),
(2, 'kent', '4829c5b22dc63be76b58f95a07dd8ec0$2390f61570f01a1251ede289300124e3c00a61487edf9cf5e39b9ba1fb1e98f3', '2026-12-03 00:54:38');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `items`
--
ALTER TABLE `items`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_user_sku` (`user_id`,`sku`),
  ADD KEY `supplier_id` (`supplier_id`);

--
-- Indexes for table `restock_logs`
--
ALTER TABLE `restock_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `item_id` (`item_id`);

--
-- Indexes for table `suppliers`
--
ALTER TABLE `suppliers`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `items`
--
ALTER TABLE `items`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `restock_logs`
--
ALTER TABLE `restock_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT for table `suppliers`
--
ALTER TABLE `suppliers`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `items`
--
ALTER TABLE `items`
  ADD CONSTRAINT `items_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `items_ibfk_2` FOREIGN KEY (`supplier_id`) REFERENCES `suppliers` (`id`) ON DELETE SET NULL;

--
-- Constraints for table `restock_logs`
--
ALTER TABLE `restock_logs`
  ADD CONSTRAINT `restock_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `restock_logs_ibfk_2` FOREIGN KEY (`item_id`) REFERENCES `items` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `suppliers`
--
ALTER TABLE `suppliers`
  ADD CONSTRAINT `suppliers_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
