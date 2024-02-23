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
  CONSTRAINT `destination` FOREIGN KEY (`destination`) REFERENCES `user` (`iduser`),
  CONSTRAINT `source` FOREIGN KEY (`source`) REFERENCES `user` (`iduser`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `user` (
  `iduser` int NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `password` varchar(600) NOT NULL,
  `phone` varchar(45) NOT NULL,
  `mail` varchar(45) NOT NULL,
  PRIMARY KEY (`iduser`),
  UNIQUE KEY `iduser_UNIQUE` (`iduser`),
  UNIQUE KEY `name_UNIQUE` (`name`),
  UNIQUE KEY `phone_UNIQUE` (`phone`),
  UNIQUE KEY `mail_UNIQUE` (`mail`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
