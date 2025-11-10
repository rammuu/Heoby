package com.heoby.scarecrow.repository;

import com.heoby.global.common.entity.Scarecrow;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ScarecrowRepository extends JpaRepository<Scarecrow, String> {

    List<Scarecrow> findByUser_UserUuid(String userUuid);

    @Query("""
        SELECT s
        FROM Scarecrow s
        WHERE s.user.userUuid = :userUuid
        ORDER BY s.createdAt DESC
        """)
    List<Scarecrow> findMyScarecrows(@Param("userUuid") String userUuid);

    @Query("""
        SELECT s
        FROM Scarecrow s
        WHERE s.villageId = :villageId
        ORDER BY s.createdAt DESC
        """)
    List<Scarecrow> findVillageScarecrows(@Param("villageId") Long villageId);

    List<Scarecrow> findByCrowUuidIn(List<String> crowUuids);

    // LeaderDashboardService에서 사용할 메서드
    List<Scarecrow> findByUser_UserUuidIn(List<String> userUuids);
}