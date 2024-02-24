<<<<<<< HEAD
-- MySQL dump 10.13  Distrib 8.0.36, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: projets2_schema
-- ------------------------------------------------------
-- Server version	8.0.35

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `messages`
--

DROP TABLE IF EXISTS `messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
=======
>>>>>>> dec3adb95327a094a9e2a3dea33135001aeb03c1
CREATE TABLE `messages` (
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
  KEY `source_idx` (`source`),
<<<<<<< HEAD
  CONSTRAINT `fk_destination` FOREIGN KEY (`destination`) REFERENCES `user` (`iduser`),
  CONSTRAINT `fk_source` FOREIGN KEY (`source`) REFERENCES `user` (`iduser`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `messages`
--

LOCK TABLES `messages` WRITE;
/*!40000 ALTER TABLE `messages` DISABLE KEYS */;
INSERT INTO `messages` VALUES (10,32,'Michel',31,'Michel2','2024-02-24 17:32:37','test','test'),(11,32,'Michel',31,'Michel2','2024-02-24 17:39:14','test','gdgd');
/*!40000 ALTER TABLE `messages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
=======
  CONSTRAINT `destination` FOREIGN KEY (`destination`) REFERENCES `user` (`iduser`),
  CONSTRAINT `source` FOREIGN KEY (`source`) REFERENCES `user` (`iduser`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

>>>>>>> dec3adb95327a094a9e2a3dea33135001aeb03c1
CREATE TABLE `user` (
  `iduser` int NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `password` varchar(600) NOT NULL,
  `phone` varchar(45) NOT NULL,
  `mail` varchar(45) NOT NULL,
<<<<<<< HEAD
  `profile_picture` varchar(255) NOT NULL DEFAULT 'default.jpg',
=======
>>>>>>> dec3adb95327a094a9e2a3dea33135001aeb03c1
  PRIMARY KEY (`iduser`),
  UNIQUE KEY `iduser_UNIQUE` (`iduser`),
  UNIQUE KEY `name_UNIQUE` (`name`),
  UNIQUE KEY `phone_UNIQUE` (`phone`),
  UNIQUE KEY `mail_UNIQUE` (`mail`)
<<<<<<< HEAD
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user`
--

LOCK TABLES `user` WRITE;
/*!40000 ALTER TABLE `user` DISABLE KEYS */;
INSERT INTO `user` VALUES (31,'Michel2','$2b$12$YAtaPgJDbWbNKLR2qS3moenzaHeafO9kjFb.QPSj4tGLO0p.9WUcu','0000','cannoux.michel@hotmail.fr','5472d1b09d3d724228109d381d617326.jpg'),(32,'Michel','$2b$12$40NEyY8mbLweZ60qRsU2WOwbPUfBS7.vBlECuCdSw5XxBIwn9Uspq','0001','cannouxmic@cy-tech.fr','default.jpg');
/*!40000 ALTER TABLE `user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'projets2_schema'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2024-02-24 19:44:33
=======
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
>>>>>>> dec3adb95327a094a9e2a3dea33135001aeb03c1
