-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: Feb 24, 2024 at 08:59 PM
-- Server version: 8.0.31
-- PHP Version: 8.0.26

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `cyber`
--

-- --------------------------------------------------------

--
-- Table structure for table `messages`
--

DROP TABLE IF EXISTS `messages`;
CREATE TABLE IF NOT EXISTS `messages` (
  `idmessages` int NOT NULL AUTO_INCREMENT,
  `source` int DEFAULT NULL,
  `source_name` varchar(45) NOT NULL,
  `destination` int DEFAULT NULL,
  `destination_name` varchar(45) DEFAULT NULL,
  `date` datetime NOT NULL,
  `object` varchar(45) DEFAULT NULL,
  `message` mediumtext,
  PRIMARY KEY (`idmessages`),
  UNIQUE KEY `idmessages_UNIQUE` (`idmessages`),
  KEY `destination_idx` (`destination`),
  KEY `source_idx` (`source`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `messages`
--

INSERT INTO `messages` (`idmessages`, `source`, `source_name`, `destination`, `destination_name`, `date`, `object`, `message`) VALUES
(9, 32, 's', 32, 's', '2024-02-24 15:43:30', 'myself', 's');

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
CREATE TABLE IF NOT EXISTS `user` (
  `iduser` int NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `password` varchar(600) NOT NULL,
  `phone` varchar(45) NOT NULL,
  `mail` varchar(45) NOT NULL,
  `profile_picture` varchar(255) NOT NULL DEFAULT 'default.jpg',
  `public_key` varchar(2000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `private_key` varchar(2000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`iduser`),
  UNIQUE KEY `iduser_UNIQUE` (`iduser`),
  UNIQUE KEY `name_UNIQUE` (`name`),
  UNIQUE KEY `phone_UNIQUE` (`phone`),
  UNIQUE KEY `mail_UNIQUE` (`mail`)
) ENGINE=InnoDB AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`iduser`, `name`, `password`, `phone`, `mail`, `profile_picture`, `public_key`, `private_key`) VALUES
(25, 'Michel', '$2b$12$zaKWcWeRagCLgd8LT4s1p.RKoz/loT1QZ14z1LL9y7lnjr1WB6lI.', '0695536519', 'cannoux.michel@hotmail.fr', 'default.jpg', '', ''),
(28, 'Michel2', '$2b$12$rpxB.WGp8m2KaEWpKWi4F.NHlVVGiHMsMqDqszDAGQSod9wKyTooW', '56058029', 'oneoclockqimj@outlook.fr', 'default.jpg', '', ''),
(29, 'Michel3a', '$2b$12$bf1q/UKkQSKO8ddf3gVDpeVVEZQbg5k216ApDZDD1SyNslfBAbl3K', '555222', 'cannoux.michel@GMAIL.fr', 'default.jpg', '', ''),
(30, 'Michel5', '$2b$12$ehPg0Yi07nRM92HTMc4YF.jOJagoVK8VeSLttejY24zbFogbzvbcy', '06955365198', 'cannoux.michel@gmail.com', 'default.jpg', '', ''),
(31, 'saaruhan', '$2b$12$/U7jeFuDTbRGH/iJBkOy5eaKGripKhxLa0ojI69Kh5Vgbuo1s.gOe', 'a', 'sellapph@cy-tech.fr', 'default.jpg', '', ''),
(32, 's', '$2b$12$m/DEPXSDBy7BeEHJTQKF2ecp/EWTKspjNtkiqXeHK9ezTnmWlu.CK', '789456123', 's@s', 'default.jpg', '', ''),
(33, 'f', '$2b$12$sFxtLHa1YRGnZCO6moTRReQ.wTsag8rLaGM7TR/cxf6x1FuFCrYQO', 'f', 'f@f', 'default.jpg', '', ''),
(34, 'k', '$2b$12$7EexMiviV2z7UfNb1NaK6.SXmWgZBa2WalHQwc8ILfvwK1NWqea5K', '4', 'k@k', 'default.jpg', '-----BEGIN RSA PUBLIC KEY-----\nMIGJAoGBAIcRAoDyqj+uhnGqVdYNxzWI9PlNdMMlu1fy3ItVtj963ePYXLi7k7SN\nScPlFSEsXprQxM6n+ZxjAWQzMss4dzk4tNkKyvizb68xPLw3VQirFHkP7VUyM+UT\n+048dxLH73fMcdNFceM4+noH8QQUfSB+MDRpKgBDgHdwuEPsPZrdAgMBAAE=\n-----END RSA PUBLIC KEY-----\n', '-----BEGIN RSA PRIVATE KEY-----\nMIICXwIBAAKBgQCHEQKA8qo/roZxqlXWDcc1iPT5TXTDJbtX8tyLVbY/et3j2Fy4\nu5O0jUnD5RUhLF6a0MTOp/mcYwFkMzLLOHc5OLTZCsr4s2+vMTy8N1UIqxR5D+1V\nMjPlE/tOPHcSx+93zHHTRXHjOPp6B/EEFH0gfjA0aSoAQ4B3cLhD7D2a3QIDAQAB\nAoGAaXFbDgXj6UE7jiMXTbuF6IJaFQJmBC9BuWBM0q4AUECAV27CvCkcH5kpnDgM\nLdCwrpYK/vZdxLv6Cxp4qIBPe65cLAYynYnbT8bumNIXzisqqU9LcnjJVSnaUdiI\n3mzkblTAv8VJWCFOCWKHTmjpCLowHnFe9SVvwFHTbeHF9yECRQCq8UEcBWzULwgC\nndQ4Wt0uF16hnhhgajsFeAAletygh8iMfl991MwY/S90uIFix/nSMxao+Mpzu9zw\nqz44VILAlraM5QI9AMpF2szv0ZAbQ24VLTvhRweCWQckNbxQX8MFApeCwVuU2uPP\nqe/ogh1tgzHpJF+FHdC5Ndpppy5DpaVumQJEHarNL/3JC3I2I64cnMM4S72GkOoN\nNP56y9ItxFN0Yu/t4GQ2UnJSEawvRkSXP/uQ4eg38I9tI3ThPWua2s/f+WiuufkC\nPAQPAMPp7/eHRIQZ8q1n6MfyypyFEnrz1egQ2qt1mTGgPAAkM5G3xZyXjPFcbzln\nb2C3xqfaRNt9yf4WyQJEOqqY/mDOpcimLJVKIcysg0Xy5hXK/Loemas9GqKGj8A/\nBN1dB7IgRIoXS/IvGREBR6bBJ6F44d9VdOw8N3g+Hcfb5No=\n-----END RSA PRIVATE KEY-----\n');

--
-- Constraints for dumped tables
--

--
-- Constraints for table `messages`
--
ALTER TABLE `messages`
  ADD CONSTRAINT `destination` FOREIGN KEY (`destination`) REFERENCES `user` (`iduser`),
  ADD CONSTRAINT `source` FOREIGN KEY (`source`) REFERENCES `user` (`iduser`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
