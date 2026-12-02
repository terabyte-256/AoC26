module AuxiliaryFunctions

    function encodePolynomial(base::BigInt, array::Vector{BigInt})::BigInt
        return sum(x -> base^x , array)
    end

    #
    function getFrequency(rep::BigInt, base::BigInt, array::Vector{BigInt})::Function
        return function (index::BigInt)
            return floor(rep/array[index]) % base
        end
    end
    # =#
end

module Main
    import AuxiliaryFunctions

    filepath::String = joinpath(@__DIR__, "numbers.txt")
    numbers::Vector{BigInt} = parse.(BigInt, eachline(filepath))

    base::BigInt = length(numbers) + 1
    rep::BigInt = AuxiliaryFunctions.encodePolynomial(base, numbers)
    look(index::BigInt) = AuxiliaryFunctions.getFrequency(rep, base, numbers)(index)

    num_1 = 1
    num_2 = 1
    num_3 = 1

    for i in 1:length(numbers)
        fq = look(i)
        if fq > look(num_3)
            num_3 = i
            if fq > look(num_2)
                num_3, num_2 = num_2, i
                if fq > look(num_1)
                    num_2, num_1 = num_1, i
                end
            end
        end
    end

    @println("The most common number is: ", numbers[num_1], " with frequency: ", look(num_1))
    @println("The second most common number is: ", numbers[num_2], " with frequency: ", look(num_2))
    @println("The third most common number is: ", numbers[num_3], " with frequency: ", look(num_3))
    @println("The product of the three most common numbers is: ", numbers[num_1] * numbers[num_2] * numbers[num_3])

end